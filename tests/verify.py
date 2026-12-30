"""Integration checks for the agent binary. No live sites or browser profiles."""
from driver import *
import unittest

def pipe(requests,origin=None):
    args=[CB]+(['--origin',origin] if origin else [])
    inp=b'\n'.join((compact(r).encode() if type(r)==dict else r) for r in requests)
    p=subprocess.run(args,input=inp,capture_output=True,timeout=10)
    assert p.returncode==0,p.stderr[:120]
    out=[json.loads(x) for x in p.stdout.splitlines()]
    assert len(out)==len(requests),(len(out),len(requests))
    return out

class Protocol(unittest.TestCase):
    def test_byte_frames_and_reset(self):
        s='🌲 tea é '*15000
        page=dict(op='text',selector='p',html='<p>'+s+'</p>')
        read=dict(op='text',selector='p')
        values=pipe([b'{broken',b'\xff',page,read,read,dict(op='reset'),read])
        self.assertEqual([x.get('error') for x in values],['invalid_json','invalid_json',None,None,None,None,'no_document'])
        self.assertEqual([x['result'] for x in values[2:5]],[s.strip()]*3)
    def test_read_validation(self):
        query=dict(op="text",selector="#p")
        result=pipe([{**query,'html':"<p id=p>A</p>"},query,query,{**query,'html':"<p id=p>B</p>"},query,{**query,'revision':1},dict(op="nonsense"),b'{"op":"text","op":"open"}'])
        self.assertEqual([x.get('result') for x in result[:5]],['A','A','A','B','B'])
        self.assertEqual([x.get('error') for x in result[5:]],['stale_revision','invalid_request','invalid_json'])
    def test_dynamic_and_delayed(self):
        html="""<p id=p>Loading</p><script>setTimeout(()=>{let p=document.querySelector('#p');p.textContent="Ready";p.className='done'},30)</script>"""
        q=dict(op="text",selector="#p",html=html)
        out=pipe([{**q,'mode':'static'},{**q,'wait':'#p.done'},{**q,'wait':'#no'}])
        self.assertEqual([o.get('result') for o in out],['Loading','Ready',None])
        self.assertEqual(out[-1]['error'],'not_ready')
    def test_edited_value_and_old_handle(self):
        form="""<input id='q' placeholder='Search' value='old'><button onclick="document.querySelector('#out').textContent=document.querySelector('#q').value">Go</button><p id="out">Idle</p>"""
        r=pipe([dict(op='snapshot',html=form),dict(op='fill',target='@e1',value='Crimson',revision=1),dict(op='click',target='@e2',revision=1),dict(op='click',target='@e2',revision=2,selector='#out')])
        self.assertIn('@e1',r[0]['result'])
        self.assertEqual(r[1]['result'],True)
        self.assertEqual(r[2]['error'],'stale_revision')
        self.assertEqual(r[3]['result'],'Crimson')
    def test_untrusted_actions(self):
        html="<input id='p' type=password value='demo-0123'><button disabled>One</button><button>Two</button><button hidden id='gone'>Three</button>"
        r=pipe([dict(op='snapshot',html=html),dict(op='fill',target='#p',value='no',revision=1),dict(op='click',target='button',revision=2),dict(op='click',target='#gone',revision=3)])
        self.assertNotIn('demo-0123',str(r[0]))
        self.assertEqual(r[1]['error'],'password_denied')
        self.assertEqual(r[2]['error'],'target_missing_or_ambiguous')
        self.assertIn('error',r[3])
    def test_no_grant(self):
        for url in ['https://example.org/','file:///tmp/a','http://127.0.0.1:3456/']:
            self.assertEqual(pipe([dict(op='open',url=url)])[0]['error'],'origin_denied')
    def test_missing_column(self):
        r=pipe([dict(op='extract',html='<div><i>1</i></div><div><i>2</i><b>5</b></div>',selector='div',fields=[dict(name='a',selector='i'),dict(name='b',selector='b')])])
        self.assertEqual(r[0]['result'],[dict(a='1',b=None),dict(a='2',b='5')])
    def test_mcp(self):
        with sites() as host:
            with Client('crimson',host['local']) as c:
                self.assertEqual(c.send('tools/list',{})['tools'][0]['name'],'browse')
                self.assertEqual(c.call('text',selector='h1',url=host['local']+'/external'),'Loaded')
                self.assertEqual(c.call('text',selector='h1',url=host['local']+'/csp'),'Safe')
                with self.assertRaisesRegex(ValueError,'http_503'):c.call('open',url=host['local']+'/failure')
                with self.assertRaisesRegex(ValueError,'no_document'):c.call('text',selector='h1')
                with self.assertRaisesRegex(ValueError,'redirect_blocked'):c.call('open',url=host['local']+'/redirect')
                with self.assertRaisesRegex(ValueError,'fetch_'):c.call('open',url=host['local']+'/blocked')
                with self.assertRaisesRegex(ValueError,'origin_denied'):c.call('open',url=host['shop']+'/')
                with self.assertRaisesRegex(ValueError,'fetch_'):c.call('open',base=host['local']+'/',html="<script>fetch('/static')</script>")
    def test_stock_is_not_cached_across_navigations(self):
        with sites() as host:
            q=dict(op='text',url=host['shop']+'/stock',selector='#stock')
            r=pipe([q]*3,host['shop'])
            self.assertEqual([x.get('result') for x in r],['Sold out',None,'Available'])
            self.assertEqual(r[1]['error'],'http_503')
if __name__=='__main__':unittest.main(verbosity=2)
