from pathlib import Path
q=Path(__file__).parent; root=q.parent.parent/'.sites-checkout'
s=(root/'tools/lamps-v79/trace_world_lamps.cjs').read_text()
l=s.index("if(process.env.QA_NPC_LAMPS==='1'){\n const assert=");r=s.index("else if(process.env.QA_WEATHER==='damage')",l)
s=s[:l]+(q/'extreme_fixture.js').read_text()+'\n'+s[r:]
s=s.replace('+(process.env.QA_WORLD?"&mode=world&x="+(process.env.WORLD_X||0)+"&z="+(process.env.WORLD_Z||0):"")},matchMedia', '+(process.env.QA_WORLD?"&mode=world&x="+(process.env.WORLD_X||0)+"&z="+(process.env.WORLD_Z||0):"")+(process.env.QA_V81==="1"?"&extremeV81=1":"")},matchMedia')
assert "extremeV81=1" in s;(q/'trace_extreme.cjs').write_text(s)
s=(root/'tools/weather-v78/qa/replay_weather.py').read_text().replace("desc={'DrawBuffers'","desc={'ColorMask':'bbbb','DrawBuffers'")
s=s.replace("readings & active_attachments.get(fbo,set())","readings & set(active_attachments.get(fbo,{}).values())")
s=s.replace("if name=='framebufferTexture2D':fbref[a[3]]=fbo;active_attachments.setdefault(fbo,set()).add(a[3])","if name=='framebufferTexture2D':\n  if a[3]:fbref[a[3]]=fbo;active_attachments.setdefault(fbo,{})[a[1]]=a[3]\n  else:active_attachments.setdefault(fbo,{}).pop(a[1],None)")
s=s.replace("if name in ('deleteBuffer','deleteVertexArray'):","if name in ('deleteBuffer','deleteVertexArray','deleteFramebuffer','deleteTexture','deleteRenderbuffer'):")
s=s.replace("fn_name='DeleteBuffers' if name=='deleteBuffer' else 'DeleteVertexArrays'","fn_name={'deleteBuffer':'DeleteBuffers','deleteVertexArray':'DeleteVertexArrays','deleteFramebuffer':'DeleteFramebuffers','deleteTexture':'DeleteTextures','deleteRenderbuffer':'DeleteRenderbuffers'}[name]")
(q/'replay_extreme.py').write_text(s)
