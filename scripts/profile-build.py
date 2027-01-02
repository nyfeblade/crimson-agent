"""Build a local PGO candidate from generated offline pages and check its output."""
import json
import os
import re
import shutil
import subprocess
import tempfile
from threading import Timer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STYLES = """<style>body{font:13px system-ui}main{display:grid;grid-template-columns:1fr 2fr}
.off{display:none}.record a{font-weight:bold}article>p{padding:1em}</style>"""
WIDGET = """<main><input id="search"><button id="more">more</button><section id="status"></section><ul id="results"></ul></main>"""
# Generate a large script with short lexical names, branches, literals and scopes.
BUNDLE = "".join(
    "function rule%d(a,b){var k=a.key,t=a.rank;"
    "if(k&&t!=null&&b!==false){return t*%d+b}return -1;}\n" % (i, i + 1)
    for i in range(620)
)
LOGIC = """
(function(){
 const q=document.getElementById("search"), out=document.getElementById("results"), stamp=document.getElementById("status");
 const library=[];
 function Entry(key,rank){ this.key=key; this.rank=rank; this.tags=["item",key,rank]; }
 Entry.prototype.update=function(n){return new Entry(this.key,(this.rank+n)%101);};
 for(let n=0;n<88;n++)library.push(new Entry("place "+n,n));
 let steps=0;
 function copy(s,d){
   for(var k in s){if(Object.prototype.hasOwnProperty.call(s,k)) d[k]=s[k];}
   return d;
 }
 function label(e,i){
   var a=copy(e,{}), fields={};
   Object.defineProperty(fields,'item',{value:a,writable:true,configurable:true});
   if(/^item[0-9]/i.test(a.key)||a.key.indexOf("place")!==0)return null;
   var chip=fields.item;
   return chip.key+":"+((chip.rank+i)%7);
 }
 function draw(seed){
   let next=[], i=0;
   for(let round=0;round<2;round++) {
      for(i=0;i<library.length;i++) {
         const old=library[i], fresh=old.update(seed+round+i);
         const l=label(fresh,i);
         if(l&&i%9===0) next.push(l);
         library[i]=fresh;
      }
   }
   var li=document.createElement('li');
   li.setAttribute('data-index',String(steps));
   li.textContent=next.join(' ');
   out.appendChild(li);
   stamp.textContent=q.value+'/'+steps+'/'+next.length;
 }
 q.addEventListener('input',function(){stamp.textContent=q.value;});
 q.addEventListener('keydown',function(e){if(e.key==='Enter'){steps++;draw(steps)}});
 document.getElementById("more").addEventListener("click",function(){steps++;draw(steps)});
 draw(0);
})();
"""


def exercise(binary, env, timeout=60):
    """Bound the entire interaction, including reading replies from a hung worker."""
    with subprocess.Popen([binary], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, env=env) as worker:
        watchdog = Timer(timeout, worker.kill)
        watchdog.start()
        try:
            run_pages(worker)
            worker.stdin.close()
            if worker.wait():
                raise subprocess.CalledProcessError(worker.returncode, worker.args)
        finally:
            watchdog.cancel()
            if worker.poll() is None:
                worker.kill()

    # Exercise the capture-only raster and PNG paths too. Training pages
    # stay synthetic, offline and independent of the comparison corpus.
    cards = "".join(
        f'<section class="record"><h2>Platform {i}</h2><a href="/{i}">Travel times</a>'
        '<p>Change at Central Station for the coastal route.</p></section>'
        for i in range(36)
    )
    with tempfile.TemporaryDirectory() as folder:
        frame = Path(folder) / "train.png"
        doc = STYLES + """<style>article{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px}
            .record{border:1px solid #777;border-radius:8px;padding:10px}
            .record h2{font:600 19px Arial;color:#345}</style><article>""" + cards + "</article>"
        subprocess.run([binary, "screenshot", "-", "--strict", "-o", frame],
                       input=doc, text=True, check=True, env=env, timeout=timeout)
        if not frame.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            raise RuntimeError("Invalid capture during profile training")


def run_pages(worker):
    """Use a single worker for repeated edits and independent static reads."""
    revision = None

    def send(op, **fields):
        nonlocal revision
        if op in ("fill", "press", "click"):
            fields["revision"] = revision
        worker.stdin.write(json.dumps(dict(op=op, **fields)) + "\n")
        worker.stdin.flush()
        reply = json.loads(worker.stdout.readline())
        if "error" in reply:
            raise RuntimeError((op, reply["error"]))
        revision = reply["revision"]
        return reply.get("result")

    for _ in range(6):
        send("open", mode="live", html=STYLES + WIDGET + "<script>" + BUNDLE + LOGIC + "</script>")
        for step in range(1, 11):
            value = f"route {step}"
            send("fill", target="#search", value=value)
            if step % 3:
                send("press", target="#search", value="Enter")
            else:
                send("click", target="#more")
            if send("text", selector="#status") != f"{value}/{step}/20":
                raise RuntimeError("Incorrect status after edit")
            rows = send("extract", selector="li", fields=[{"name": "rank"}], flat=True)
            if len(rows) != step + 1 or any(not row.startswith("place ") for row in rows):
                raise RuntimeError("Incorrect list after edit")

    for n in range(110):
        count = 40 + n % 39
        body = "".join(
            f'<section class="record"><a href="/route/{i}">Station {i}'
            '<span class=off>hidden</span></a><p>Open &amp; ready</p></section>'
            for i in range(count)
        )
        html = STYLES + "<article><h1>Travel guide</h1><p>Locations</p>" + body + "</article>"
        fields = [{"name": "title"}, {"name": "path", "attr": "href"}]
        rows = send("extract", html=html, mode="static", selector="section.record a",
                    fields=fields, visible=n % 4 == 0)
        if len(rows) != count or any(r["path"] != f"/route/{i}" for i, r in enumerate(rows)):
            raise RuntimeError("Incorrect extracted links")
        if n % 6 == 0 and "Locations" not in send("text", selector="article"):
            raise RuntimeError("Missing article text")


def check_profile(log):
    if any(int(count) for count in re.findall(r"pgo:\s*(\d+) stale fn", log)):
        raise RuntimeError("Blood rejected stale functions in the generated profile")


def main():
    blood = os.environ.get("BLOOD", "blood")
    profdata = os.environ.get("LLVM_PROFDATA")
    if not profdata and shutil.which("xcrun"):
        profdata = subprocess.check_output(["xcrun", "-find", "llvm-profdata"], text=True).strip()
    tool = shutil.which(profdata or "llvm-profdata")
    if not tool:
        raise SystemExit("Set LLVM_PROFDATA to the llvm-profdata matching your compiler.")
    env = os.environ.copy()
    env["PATH"] = str(Path(tool).parent) + os.pathsep + env["PATH"]
    out = ROOT / "bin" / "crimson-profiled"
    out.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp)
        generated, optimized = work / "instrumented", work / "optimized"
        profile = work / "merged.profdata"
        build = [blood, "--db", str(work / "db"), "build", "crimson.agent.main",
                 "--release", "--opt", "3", "--lto", "full", "--pgo"]
        subprocess.run([*build, f"generate={work}", "-o", generated], cwd=ROOT, env=env, check=True)
        exercise(generated, dict(env, LLVM_PROFILE_FILE=str(work / "training-%p.profraw")))
        traces = list(work.glob("training-*.profraw"))
        if not traces:
            raise RuntimeError("No LLVM profile was recorded")
        subprocess.run([tool, "merge", "-o", profile, *traces], check=True)
        compiled = subprocess.run([*build, f"use={profile}", "-o", optimized], cwd=ROOT, env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(compiled.stdout, end="")
        compiled.check_returncode()
        check_profile(compiled.stdout)
        exercise(optimized, env)
        optimized.replace(out)
    print(f"Checked offline workload and saved {out}")


if __name__ == "__main__":
    main()
