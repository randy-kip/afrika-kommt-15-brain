"""Builds the PowerPoint export from the recorded motion clips (no extra Python packages needed).

Each click of the web deck becomes one PowerPoint slide. Its motion clip plays automatically when the
slide appears and stays on the last frame, so clicking through PowerPoint looks like clicking through the deck.
- Fellow carousels move on by themselves after 11 seconds (a click still moves on sooner), like the deck.
- The blooper reel is the original video, playing in its frame on the slide.
- Speaker notes from the deck are on the first PowerPoint slide of each deck slide.
No sound effects (the clips are silent); the blooper reel keeps its sound.

Usage: node scripts/export-motion.mjs  (records exports/motion/)  then  python scripts/build-pptx.py
Output: exports/ak15-deck-motion-<date>.pptx
"""
import datetime, json, os, zipfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOT = os.path.join(ROOT, "exports", "motion")
MEDIA = os.path.join(ROOT, "release", "deck", "media")
OUT = os.path.join(ROOT, "exports", f"ak15-deck-motion-{datetime.date.today().isoformat()}.pptx")
W, H, PX = 12192000, 6858000, 6350  # 16:9 slide in EMU; 1 deck pixel (of 1920) = 6350 EMU

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT = "application/vnd.openxmlformats-officedocument.presentationml"
HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
GRP = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/>'
       '<a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')

def rels(items):
    return HDR + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(
        f'<Relationship Id="{i}" Type="{t}" Target="{g}"/>' for i, t, g in items) + "</Relationships>"

def theme(name):
    clr = "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k, v in [("dk2", "173B20"), ("lt2", "F4EFE3"), ("accent1", "2E6B3A"), ("accent2", "A8924A"),
        ("accent3", "D8BF6A"), ("accent4", "C0392B"), ("accent5", "4DA3FF"), ("accent6", "8FB4E8"), ("hlink", "2E6B3A"), ("folHlink", "A8924A")])
    fill = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    return (HDR + f'<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="{name}"><a:themeElements>'
        f'<a:clrScheme name="AK15"><a:dk1><a:srgbClr val="10220F"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>{clr}</a:clrScheme>'
        '<a:fontScheme name="AK15"><a:majorFont><a:latin typeface="Inter Tight"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
        '<a:minorFont><a:latin typeface="Inter"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
        f'<a:fmtScheme name="AK15"><a:fillStyleLst>{fill * 3}</a:fillStyleLst>'
        '<a:lnStyleLst>' + '<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>' * 3 + '</a:lnStyleLst>'
        '<a:effectStyleLst>' + '<a:effectStyle><a:effectLst/></a:effectStyle>' * 3 + '</a:effectStyleLst>'
        f'<a:bgFillStyleLst>{fill * 3}</a:bgFillStyleLst></a:fmtScheme></a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>')

CLRMAP = ('bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" '
          'accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"')

def movie_pic(spid, name, x, y, w, h, r_link, r_media, r_img):
    return (f'<p:pic><p:nvPicPr><p:cNvPr id="{spid}" name="{name}"><a:hlinkClick r:id="" action="ppaction://media"/></p:cNvPr>'
            '<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr>'
            f'<p:nvPr><a:videoFile r:link="{r_link}"/><p:extLst><p:ext uri="{{DAA4B4D4-6D71-4841-9C94-3DA56B2B5D06}}">'
            f'<p14:media xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" r:embed="{r_media}"/></p:ext></p:extLst></p:nvPr></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{r_img}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')

def image_pic(spid, name, r_img):
    return (f'<p:pic><p:nvPicPr><p:cNvPr id="{spid}" name="{name}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{r_img}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{W}" cy="{H}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')

def autoplay(spid, ms, vol=80000):
    # "Start: automatically" for one video, the same structure PowerPoint writes
    return ('<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:par><p:cTn id="2" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
            '<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            '<p:par><p:cTn id="4" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="afterEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="5" dur="{ms}" fill="hold"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:cmd>'
            '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
            f'<p:video><p:cMediaNode vol="{vol}"><p:cTn id="6" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cMediaNode></p:video>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')

def notes_xml(text):
    paras = "".join(f'<a:p><a:r><a:rPr lang="en-GB" dirty="0"/><a:t>{escape(line)}</a:t></a:r></a:p>' for line in (text or "").split("\n")) or '<a:p><a:endParaRPr lang="en-GB"/></a:p>'
    return (HDR + f'<p:notes {NS}><p:cSld><p:spTree>{GRP}'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/>{paras}</p:txBody></p:sp></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')

NOTES_MASTER = (HDR + f'<p:notesMaster {NS}><p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg><p:spTree>{GRP}'
    '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg" idx="2"/></p:nvPr></p:nvSpPr>'
    '<p:spPr><a:xfrm><a:off x="381000" y="685800"/><a:ext cx="6096000" cy="3429000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln w="12700"><a:solidFill><a:prstClr val="black"/></a:solidFill></a:ln></p:spPr></p:sp>'
    '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" sz="quarter" idx="3"/></p:nvPr></p:nvSpPr>'
    '<p:spPr><a:xfrm><a:off x="685800" y="4343400"/><a:ext cx="5486400" cy="4114800"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
    '<p:txBody><a:bodyPr vert="horz" lIns="91440" tIns="45720" rIns="91440" bIns="45720" rtlCol="0"/><a:lstStyle/><a:p><a:r><a:rPr lang="en-GB"/><a:t>Notes</a:t></a:r></a:p></p:txBody></p:sp>'
    f'</p:spTree></p:cSld><p:clrMap {CLRMAP}/><p:notesStyle><a:lvl1pPr marL="0" algn="l" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
    '<a:defRPr sz="1200" kern="1200"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl1pPr></p:notesStyle></p:notesMaster>')

def main():
    man = json.load(open(os.path.join(MOT, "manifest.json"), encoding="utf-8"))
    keys = sorted(man)
    z = zipfile.ZipFile(OUT, "w", zipfile.ZIP_STORED)  # mp4/png are already compressed
    put = lambda name, data: z.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED if name.endswith((".xml", ".rels")) else zipfile.ZIP_STORED)
    over = []
    blooper_frame = None  # the state just before the reel plays: its last frame shows the framed poster
    for n, k in enumerate(keys, 1):
        st = man[k]
        sl_rels = [("rId1", f"{R}/slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", f"{R}/notesSlide", f"../notesSlides/notesSlide{n}.xml")]
        tree, timing = "", ""
        if st.get("blooper") and os.path.exists(os.path.join(MEDIA, "bloopers.mp4")):
            z.write(os.path.join(MEDIA, "bloopers.mp4"), "ppt/media/bloopers.mp4") if "ppt/media/bloopers.mp4" not in z.namelist() else None
            if "ppt/media/bloopers-poster.jpg" not in z.namelist():
                z.write(os.path.join(MEDIA, "bloopers-poster.jpg"), "ppt/media/bloopers-poster.jpg")
            bg = blooper_frame or k
            if f"ppt/media/poster{bg}.png" not in z.namelist():
                z.write(os.path.join(MOT, "posters", bg + ".png"), f"ppt/media/poster{bg}.png")
            sl_rels += [("rId3", f"{R}/image", f"../media/poster{bg}.png"), ("rId4", f"{R}/video", "../media/bloopers.mp4"),
                        ("rId5", "http://schemas.microsoft.com/office/2007/relationships/media", "../media/bloopers.mp4"), ("rId6", f"{R}/image", "../media/bloopers-poster.jpg")]
            tree = image_pic(2, "Slide", "rId3") + movie_pic(3, "Blooper reel", 300 * PX, 250 * PX, 1320 * PX, 743 * PX, "rId4", "rId5", "rId6")
            timing = autoplay(3, 89500, vol=100000)
        else:
            z.write(os.path.join(MOT, "clips", k + ".mp4"), f"ppt/media/clip{k}.mp4")
            z.write(os.path.join(MOT, "posters", k + ".png"), f"ppt/media/poster{k}.png")
            sl_rels += [("rId3", f"{R}/video", f"../media/clip{k}.mp4"), ("rId4", "http://schemas.microsoft.com/office/2007/relationships/media", f"../media/clip{k}.mp4"),
                        ("rId5", f"{R}/image", f"../media/poster{k}.png")]
            tree = movie_pic(2, f"Motion {st['slide']}.{st['step']}", 0, 0, W, H, "rId3", "rId4", "rId5")
            timing = autoplay(2, int(st["seconds"] * 1000) + 500, vol=0)
            nxt = man.get(keys[n]) if n < len(keys) else None
            if nxt and nxt.get("blooper"):
                blooper_frame = k
        trans = '<p:transition advTm="11000"/>' if st.get("carousel") else ""
        put(f"ppt/slides/slide{n}.xml", HDR + f'<p:sld {NS}><p:cSld><p:spTree>{GRP}{tree}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>{trans}{timing}</p:sld>')
        put(f"ppt/slides/_rels/slide{n}.xml.rels", rels(sl_rels))
        title = f"Deck slide {st['slide']}" + (f", click {st['step']}" if st["step"] else "") + f": {st['title']}"
        put(f"ppt/notesSlides/notesSlide{n}.xml", notes_xml(title + ("\n\n" + st["notes"] if st.get("notes") else "")))
        put(f"ppt/notesSlides/_rels/notesSlide{n}.xml.rels", rels([("rId1", f"{R}/notesMaster", "../notesMasters/notesMaster1.xml"), ("rId2", f"{R}/slide", f"../slides/slide{n}.xml")]))
        over += [(f"/ppt/slides/slide{n}.xml", f"{CT}.slide+xml"), (f"/ppt/notesSlides/notesSlide{n}.xml", f"{CT}.notesSlide+xml")]
    count = len(keys)
    put("ppt/presentation.xml", HDR + f'<p:presentation {NS} saveSubsetFonts="1"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        '<p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst><p:sldIdLst>' + "".join(f'<p:sldId id="{255 + i}" r:id="rId{9 + i}"/>' for i in range(1, count + 1)) +
        f'</p:sldIdLst><p:sldSz cx="{W}" cy="{H}"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
    put("ppt/_rels/presentation.xml.rels", rels([("rId1", f"{R}/slideMaster", "slideMasters/slideMaster1.xml"), ("rId2", f"{R}/notesMaster", "notesMasters/notesMaster1.xml"),
        ("rId3", f"{R}/theme", "theme/theme1.xml"), ("rId4", f"{R}/presProps", "presProps.xml"), ("rId5", f"{R}/viewProps", "viewProps.xml"), ("rId6", f"{R}/tableStyles", "tableStyles.xml")] +
        [(f"rId{9 + i}", f"{R}/slide", f"slides/slide{i}.xml") for i in range(1, count + 1)]))
    put("ppt/slideMasters/slideMaster1.xml", HDR + f'<p:sldMaster {NS}><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="000000"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>{GRP}</p:spTree></p:cSld>'
        f'<p:clrMap {CLRMAP}/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>')
    put("ppt/slideMasters/_rels/slideMaster1.xml.rels", rels([("rId1", f"{R}/slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", f"{R}/theme", "../theme/theme1.xml")]))
    put("ppt/slideLayouts/slideLayout1.xml", HDR + f'<p:sldLayout {NS} type="blank" preserve="1"><p:cSld name="Blank"><p:spTree>{GRP}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    put("ppt/slideLayouts/_rels/slideLayout1.xml.rels", rels([("rId1", f"{R}/slideMaster", "../slideMasters/slideMaster1.xml")]))
    put("ppt/notesMasters/notesMaster1.xml", NOTES_MASTER)
    put("ppt/notesMasters/_rels/notesMaster1.xml.rels", rels([("rId1", f"{R}/theme", "../theme/theme2.xml")]))
    put("ppt/theme/theme1.xml", theme("AK15")); put("ppt/theme/theme2.xml", theme("AK15 notes"))
    put("ppt/presProps.xml", HDR + f'<p:presentationPr {NS}/>')
    put("ppt/viewProps.xml", HDR + f'<p:viewPr {NS}><p:normalViewPr><p:restoredLeft sz="15620"/><p:restoredTop sz="94660"/></p:normalViewPr><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>')
    put("ppt/tableStyles.xml", HDR + '<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>')
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    put("docProps/core.xml", HDR + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>AFRIKA KOMMT! 15: From Seed to Baobab</dc:title>'
        f'<dc:creator>AFRIKA KOMMT! 15</dc:creator><dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified></cp:coreProperties>')
    put("docProps/app.xml", HDR + f'<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office PowerPoint</Application><Slides>{count}</Slides><PresentationFormat>Widescreen</PresentationFormat></Properties>')
    put("_rels/.rels", rels([("rId1", f"{R}/officeDocument", "ppt/presentation.xml"),
        ("rId2", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties", "docProps/core.xml"),
        ("rId3", f"{R}/extended-properties", "docProps/app.xml")]))
    over += [("/ppt/presentation.xml", f"{CT}.presentation.main+xml"), ("/ppt/slideMasters/slideMaster1.xml", f"{CT}.slideMaster+xml"),
             ("/ppt/slideLayouts/slideLayout1.xml", f"{CT}.slideLayout+xml"), ("/ppt/notesMasters/notesMaster1.xml", f"{CT}.notesMaster+xml"),
             ("/ppt/theme/theme1.xml", "application/vnd.openxmlformats-officedocument.theme+xml"), ("/ppt/theme/theme2.xml", "application/vnd.openxmlformats-officedocument.theme+xml"),
             ("/ppt/presProps.xml", f"{CT}.presProps+xml"), ("/ppt/viewProps.xml", f"{CT}.viewProps+xml"), ("/ppt/tableStyles.xml", f"{CT}.tableStyles+xml"),
             ("/docProps/core.xml", "application/vnd.openxmlformats-package.core-properties+xml"), ("/docProps/app.xml", "application/vnd.openxmlformats-officedocument.extended-properties+xml")]
    put("[Content_Types].xml", HDR + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/><Default Extension="jpg" ContentType="image/jpeg"/><Default Extension="mp4" ContentType="video/mp4"/>' +
        "".join(f'<Override PartName="{p}" ContentType="{c}"/>' for p, c in over) + "</Types>")
    z.close()
    print(OUT, count, "slides", round(os.path.getsize(OUT) / 1048576), "MB")

if __name__ == "__main__":
    main()
