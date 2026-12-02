import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import functools
import os
_F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')
SRC={'brico':os.path.join(_F,'BricolageGrotesque[opsz,wdth,wght].ttf'),'mono':os.path.join(_F,'JetBrainsMono[wght].ttf')}
@functools.lru_cache(None)
def inst(fam,wght,opsz=None,wdth=None):
    f=TTFont(SRC[fam]); loc={'wght':wght}
    axes=[a.axisTag for a in f['fvar'].axes]
    if 'opsz' in axes: loc['opsz']=opsz or 96
    if 'wdth' in axes: loc['wdth']=wdth or 100
    f=instantiateVariableFont(f,loc); import io; b=io.BytesIO(); f.save(b); data=b.getvalue()
    return TTFont(io.BytesIO(data)), data
def text_path(text,fam='brico',wght=800,size=100,x=0,y=0,track=0.0,wdth=None,opsz=None):
    f,data=inst(fam,wght,opsz,wdth); upem=f['head'].unitsPerEm
    face=hb.Face(data); font=hb.Font(face); buf=hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font,buf,{"kern":True,"liga":True})
    gs=f.getGlyphSet(); order=f.getGlyphOrder(); s=size/upem; pen=SVGPathPen(gs)
    cx=x
    for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
        g=order[info.codepoint]
        from fontTools.pens.recordingPen import DecomposingRecordingPen
        rp=DecomposingRecordingPen(gs); gs[g].draw(rp)
        tp=TransformPen(pen,(s,0,0,-s,cx+pos.x_offset*s,y-pos.y_offset*s)); rp.replay(tp); cx+=pos.x_advance*s+track*size
    return pen.getCommands(), cx-track*size
def metrics(fam='brico',wght=800):
    f,_=inst(fam,wght); return f['head'].unitsPerEm, f['OS/2'].sCapHeight, f['OS/2'].sxHeight
