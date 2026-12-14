#!/usr/bin/env python3
"""Génère la présentation « Évaluer un RAG de bout en bout » sur le modèle EDF · DivNum v2.

Usage : python3 generer_deck.py [chemin/du/modele.pptx]
Les chiffres viennent de service-evaluation-exemple/resultats/ (évaluation k = 5, comparaisons).
"""
import copy
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

MODELE = Path(sys.argv[1] if len(sys.argv) > 1
              else "/mnt/c/Users/FlorianHorellou/Downloads/Modele_presentation_EDF_DivNum_v2.pptx")
SORTIE = Path(__file__).with_name("Evaluer_un_RAG_de_bout_en_bout_V3.pptx")

# --- Couleurs de la charte (jamais d'autre couleur) ---------------------------------
BF, BC = RGBColor(0x00, 0x1A, 0x70), RGBColor(0xCF, 0xE7, 0xFF)      # bleu foncé, bleu clair
OF, OC = RGBColor(0xFF, 0x86, 0x1D), RGBColor(0xFF, 0xE7, 0xD2)      # orange foncé, orange clair
GF, GT = RGBColor(0xF2, 0xF2, 0xF2), RGBColor(0x80, 0x80, 0x80)      # gris fond, gris texte
BM, NOIR, BLANC = RGBColor(0x10, 0x57, 0xC8), RGBColor(0, 0, 0), RGBColor(0xFF, 0xFF, 0xFF)
LEG = RGBColor(0x5A, 0x5F, 0x6B)                                     # gris légende

L, W = 0.6, 12.13          # bord gauche et largeur utile (pouces)
NBSP = " "


# --- Texte ----------------------------------------------------------------------------
def fr(t):
    """Ponctuation française : espace insécable avant : ; ? ! » et après «, et avant %."""
    t = re.sub(r" ([:;?!»])", NBSP + r"\1", t)
    t = re.sub(r"(\d) %", r"\1" + NBSP + "%", t)
    return t.replace("« ", "«" + NBSP)


def runs(p, texte, sz, couleur, gras=False, ital=False, couleur_gras=None):
    """Ajoute le texte au paragraphe ; ce qui est entre ** est en gras (libellé)."""
    for i, m in enumerate(fr(texte).split("**")):
        if not m:
            continue
        r = p.add_run()
        r.text = m
        r.font.size, r.font.italic = Pt(sz), ital
        r.font.bold = gras or i % 2 == 1
        r.font.color.rgb = (couleur_gras or couleur) if i % 2 == 1 else couleur


def texte(s, x, y, w, h, paras, sz=12, couleur=NOIR, gras=False, ital=False, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, puces=False, cgras=BF, apres=4):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, t in enumerate(paras if isinstance(paras, list) else [paras]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(apres)
        if puces:
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", "201168")
            pPr.set("indent", "-201168")
            pPr.append(parse_xml('<a:buFont xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="Arial"/>'))
            pPr.append(parse_xml('<a:buChar xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" char="&#8226;"/>'))
        runs(p, t, sz, couleur, gras, ital, cgras)
    return tb


# --- Formes ---------------------------------------------------------------------------
def rect(s, x, y, w, h, fond, ligne=None, lw=1.25, forme=MSO_SHAPE.ROUNDED_RECTANGLE):
    sh = s.shapes.add_shape(forme, Inches(x), Inches(y), Inches(w), Inches(h))
    if forme == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.0261            # coins légèrement arrondis, comme le modèle
    if fond is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fond
    if ligne is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb, sh.line.width = ligne, Pt(lw)
    sh.shadow.inherit = False
    return sh


# style -> (fond, couleur du titre, couleur du texte)
STYLES = {"bc": (BC, BF, NOIR), "oc": (OC, BF, NOIR), "fonce": (BF, BLANC, BLANC),
          "tranche": (OF, BLANC, BLANC), "gris": (GF, GT, GT)}


def bloc(s, x, y, w, h, titre, lignes, style="bc", sz=15, puces=True):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    texte(s, x + 0.25, y + 0.15, w - 0.5, 0.4, titre, sz=16, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 0.62, w - 0.5, h - 0.75, lignes, sz=sz, couleur=cx, puces=puces)


def bloc_tranche(s, x, y, w, h, choix, lignes, etiquette="Tranché", style="tranche"):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    texte(s, x + 0.25, y + 0.15, w - 0.5, 0.3, etiquette, sz=12, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 0.5, w - 0.5, 1.0, choix, sz=20, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 1.65, w - 0.5, h - 1.8, lignes, sz=15, couleur=cx)


def bandeau(s, y, h, t, genre="lecture"):
    fond, cx, cg = {"essentiel": (OF, BLANC, BLANC), "lecture": (BC, NOIR, BF),
                    "plus_tard": (GF, GT, GT)}[genre]
    rect(s, L, y, W, h, fond)
    texte(s, L + 0.25, y, W - 0.5, h, t, sz=14, couleur=cx, cgras=cg, anchor=MSO_ANCHOR.MIDDLE, apres=0)


def legende(s, y, t, x=L, w=W):
    texte(s, x, y, w, 0.3, t, sz=11, couleur=LEG, ital=True)


def carte(s, x, y, w, h, glyphe, titre, t, style="bc"):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    p = rect(s, x + 0.25, y + 0.25, 0.55, 0.55, BF if style != "tranche" else BLANC, forme=MSO_SHAPE.OVAL)
    tf = p.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    runs(tf.paragraphs[0], glyphe, 16, BLANC if style != "tranche" else OF, gras=True)
    texte(s, x + 0.25, y + 1.0, w - 0.5, 0.45, titre, sz=18, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 1.5, w - 0.5, h - 1.6, t, sz=13, couleur=cx)


def chiffre(s, x, y, w, h, nombre, phrase, style="bc", grand=36):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    texte(s, x + 0.25, y + 0.12, w - 0.5, 0.8, nombre, sz=grand, couleur=BF, gras=True)
    texte(s, x + 0.25, y + 0.12 + grand / 72 * 1.35, w - 0.5, h - 0.9, phrase, sz=13, couleur=NOIR)


def noeud(s, x, y, w, h, t, genre="bc", sz=13):
    fond, cx = {"bc": (BC, BF), "oc": (OC, BF), "essentiel": (OF, BLANC), "gris": (GF, GT)}[genre]
    sh = rect(s, x, y, w, h, fond, ligne=BF if genre != "essentiel" else OF, lw=1.25)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.1)
    tf.margin_top = tf.margin_bottom = Inches(0.05)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, ligne in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        runs(p, ligne, sz, cx, gras=(i == 0))
    return sh


def fleche(s, x1, y1, x2, y2):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb, c.line.width = BF, Pt(1.75)
    c.line._get_or_add_ln().append(parse_xml(
        '<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" type="triangle" w="med" len="med"/>'))


def conteneur(s, x, y, w, h, titre):
    rect(s, x, y, w, h, None, ligne=BM, lw=1.25)
    texte(s, x + 0.2, y + 0.1, w - 0.4, 0.3, titre.upper(), sz=11, couleur=BM, gras=True)


def etapes(s, y, h_tete, h_corps, items, x=L, w=W, en_cours=None, gap=0.4):
    """Colonnes côte à côte : en-tête bleu foncé, corps clair en alternance, flèche entre elles."""
    n = len(items)
    cw = (w - gap * (n - 1)) / n
    for i, (tete, lignes) in enumerate(items):
        cx = x + i * (cw + gap)
        rect(s, cx, y, cw, h_tete, OF if i == en_cours else BF)
        texte(s, cx + 0.2, y, cw - 0.4, h_tete, tete, sz=14, couleur=BLANC, gras=True, anchor=MSO_ANCHOR.MIDDLE, apres=0)
        rect(s, cx, y + h_tete, cw, h_corps, BC if i % 2 == 0 else OC)
        texte(s, cx + 0.2, y + h_tete + 0.2, cw - 0.4, h_corps - 0.3, lignes, sz=14, puces=True)
        if i < n - 1:
            fleche(s, cx + cw + 0.05, y + h_tete / 2, cx + cw + gap - 0.05, y + h_tete / 2)


def tableau(s, x, y, w, entetes, lignes, largeurs, sz=11, h_ligne=0.42, h_tete=0.42, retenue=(), centre=()):
    """En-tête bleu foncé, lignes blanc et bleu clair en alternance, ligne retenue en orange clair."""
    gf = s.shapes.add_table(len(lignes) + 1, len(entetes), Inches(x), Inches(y), Inches(w),
                            Inches(h_tete + h_ligne * len(lignes)))
    t = gf.table
    t.first_row = t.horz_banding = False
    gf._element.graphic.graphicData.tbl.tblPr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    tot = sum(largeurs)
    for j, lg in enumerate(largeurs):
        t.columns[j].width = Inches(w * lg / tot)
    t.rows[0].height = Inches(h_tete)
    for i in range(len(lignes)):
        t.rows[i + 1].height = Inches(h_ligne)

    def cellule(c, tx, fond, couleur, gras, al):
        c.fill.solid()
        c.fill.fore_color.rgb = fond
        c.margin_left = c.margin_right = Inches(0.1)
        c.margin_top = c.margin_bottom = Inches(0.04)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = al
        c.text_frame.word_wrap = True
        runs(p, tx, sz, couleur, gras=gras)

    for j, e in enumerate(entetes):
        cellule(t.cell(0, j), e, BF, BLANC, True, PP_ALIGN.CENTER if j in centre else PP_ALIGN.LEFT)
    for i, ligne in enumerate(lignes):
        fond = OC if i in retenue else (BLANC if i % 2 == 0 else BC)
        for j, v in enumerate(ligne):
            cellule(t.cell(i + 1, j), v, fond, BF if j == 0 else NOIR, j == 0,
                    PP_ALIGN.CENTER if j in centre else PP_ALIGN.LEFT)


# --- Gabarit : diapositives du modèle -------------------------------------------------
prs = Presentation(str(MODELE))
LAYOUT = prs.slide_layouts.get_by_name("CONTENU")
# Les trois zones communes (étiquette, titre, numéro) sont copiées de la 2e diapositive du modèle.
_phs = {ph.placeholder_format.type: ph._element for ph in prs.slides[1].placeholders}
GAB = [copy.deepcopy(_phs[t]) for t in sorted(_phs, key=lambda t: int(t))]  # titre, étiquette, numéro
_A = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
_num = GAB[2]
_num.find(qn("p:spPr")).insert(0, parse_xml(
    f'<a:xfrm {_A}><a:off x="11091672" y="6419088"/><a:ext cx="548640" cy="274320"/></a:xfrm>'))
_rpr = _num.find(".//" + qn("a:fld")).find(qn("a:rPr"))
_rpr.set("sz", "900")
_rpr.append(parse_xml(f'<a:solidFill {_A}><a:schemeClr val="accent6"/></a:solidFill>'))
lst = prs.slides._sldIdLst
for sid in list(lst)[1:15]:                    # on garde la couverture (1) et le dos de couverture (16)
    prs.part.drop_rel(sid.rId)
    lst.remove(sid)
prs.part.rename_slide_parts([sid.rId for sid in lst])   # évite deux parties « slide16.xml »


NOTES_SP = (
    '<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
    'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
    '<p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
    '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
    '<p:spPr><a:xfrm><a:off x="685800" y="4400550"/><a:ext cx="5486400" cy="3600450"/></a:xfrm></p:spPr>'
    '<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="fr-FR"/></a:p></p:txBody></p:sp>')


def poser_notes(sl, t):
    """Notes de l'orateur : le masque de notes du modèle n'a pas de zone de texte, on l'ajoute."""
    ns = sl.notes_slide
    if ns.notes_text_frame is None:
        ns.shapes._spTree.append(parse_xml(NOTES_SP))
    ns.notes_text_frame.text = fr(t)


def fixer_texte(sp, t):
    r = sp.findall(".//" + qn("a:r"))[0]
    r.find(qn("a:t")).text = fr(t)


def nouvelle(label, titre, notes):
    assert len(titre) <= 65, f"titre trop long ({len(titre)}) : {titre}"
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    for el in GAB:
        s.shapes._spTree.append(copy.deepcopy(el))
    sps = [sh._element for sh in s.shapes]
    fixer_texte(sps[0], titre)
    fixer_texte(sps[1], label.upper())
    poser_notes(s, notes)
    return s


# --- Couverture -----------------------------------------------------------------------
def remplacer(sh, t, sz=None):
    for p in list(sh.text_frame.paragraphs)[1:]:
        p._p.getparent().remove(p._p)
    p = sh.text_frame.paragraphs[0]._p
    rs = p.findall(qn("a:r"))
    rs[0].find(qn("a:t")).text = fr(t)
    if sz:
        rs[0].find(qn("a:rPr")).set("sz", str(sz * 100))
    for ch in list(p):
        if ch.tag in (qn("a:r"), qn("a:br"), qn("a:fld")) and ch is not rs[0]:
            p.remove(ch)


couv = prs.slides[0]
textes = [sh for sh in couv.shapes if sh.name == "Text 0"]
remplacer(textes[0], "Évaluer un RAG de bout en bout", 42)
textes[0].width = Inches(12.2)
remplacer(textes[1], "Évaluer une configuration de RAG : le service, pas à pas", 26)
auteur = copy.deepcopy(textes[1].text_frame.paragraphs[0]._p)
textes[1].text_frame._txBody.append(auteur)
runs_a = auteur.findall(qn("a:r"))[0]
runs_a.find(qn("a:t")).text = "Florian Horellou · décembre 2026"
runs_a.find(qn("a:rPr")).set("sz", "1800")
poser_notes(couv,
    "Présentation d'environ 25 à 30 minutes : un service qui évalue n'importe quel RAG sur quatre niveaux, "
    "et ses résultats sur un RAG d'exemple. Public averti : on ne réexplique pas le RAG, on entre dans la méthode.")

# =====================================================================================
# V3 : trois parties (ce que fait l'application, comment elle se branche, où l'on évalue),
#      un schéma par diapositive, aucun chiffre de l'exemple.
# =====================================================================================
from pptx.enum.dml import MSO_LINE

cw, g = 2.85, (W - 4 * 2.85) / 3
bw = 3.9
bg = (W - 3 * bw) / 2


def trait(s, x1, y1, x2, y2):
    """Ligne de vie pointillée d'un schéma de séquence."""
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb, c.line.width = BM, Pt(1)
    c.line.dash_style = MSO_LINE.DASH


def schema_services(s, y=1.5):
    """Le schéma des deux services, réutilisé : service d'évaluation et RAG, reliés par les endpoints."""
    conteneur(s, L, y, 4.7, 2.55, "Service d'évaluation")
    noeud(s, L + 0.2, y + 0.45, 1.7, 0.75, "Corpus annoté", "oc")
    noeud(s, L + 0.2, y + 1.55, 1.7, 0.75, "RAPPORT.md", "oc")
    noeud(s, 3.1, y + 0.45, 1.9, 1.85, ["Les quatre", "évaluations"], "essentiel", sz=15)
    fleche(s, L + 1.9, y + 0.825, 3.1, y + 0.825)
    fleche(s, 3.1, y + 1.925, L + 1.9, y + 1.925)
    conteneur(s, 8.7, y, 4.03, 2.55, "Votre RAG")
    noeud(s, 8.95, y + 0.45, 3.53, 1.85, ["Quatre endpoints", "① ingérer · ② montrer l'index", "③ rechercher · ④ répondre"], "bc", sz=13)
    fleche(s, 5.0, y + 1.05, 8.95, y + 1.05)
    fleche(s, 8.95, y + 2.05, 5.0, y + 2.05)
    texte(s, 5.4, y + 0.62, 3.4, 0.35, "① documents · ③ ④ questions", sz=12, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
    texte(s, 5.4, y + 1.62, 3.4, 0.35, "② index · ③ ④ réponses", sz=12, couleur=BF, gras=True, align=PP_ALIGN.CENTER)


# ===================================== A. CE QUE FAIT L'APPLICATION =====================================
s = nouvelle("Ce que fait l'application", "L'application évalue une configuration de RAG",
             "En une phrase : l'application évalue une configuration de RAG. Elle a besoin de deux choses, un corpus annoté par le métier et le RAG à évaluer. "
             "Elle rend des scores, chacun écrit en une phrase compréhensible par le métier, et c'est le métier qui décide.")
noeud(s, L, 1.6, 3.4, 1.15, ["Un corpus annoté", "écrit par le métier"], "oc", sz=14)
noeud(s, L, 3.15, 3.4, 1.15, ["Une configuration du RAG", "le RAG et tous ses réglages"], "bc", sz=14)
noeud(s, 5.0, 1.9, 2.8, 2.1, ["Service", "d'évaluation"], "essentiel", sz=17)
fleche(s, L + 3.4, 2.175, 5.0, 2.175)
fleche(s, L + 3.4, 3.725, 5.0, 3.725)
noeud(s, 8.9, 1.6, 3.83, 1.15, ["Des scores", "chacun écrit en une phrase"], "bc", sz=14)
noeud(s, 8.9, 3.15, 3.83, 1.15, ["Le métier décide", "à la lecture des scores"], "oc", sz=14)
fleche(s, 7.8, 2.175, 8.9, 2.175)
fleche(s, 10.8, 2.75, 10.8, 3.15)
bloc(s, L, 4.6, bw, 1.9, "Une configuration", ["Le RAG avec ses réglages fixés : découpage, modèles, k, prompt…"], "bc", puces=False)
bloc(s, L + bw + bg, 4.6, bw, 1.9, "Un corpus", ["Des questions dont le métier connaît la bonne réponse, et où elle se trouve"], "oc", puces=False)
bloc(s, L + 2 * (bw + bg), 4.6, bw, 1.9, "Des scores", ["Un par vérification, chacun lisible par le métier"], "bc", puces=False)

s = nouvelle("Ce que fait l'application", "Une configuration : les réglages du RAG à un instant donné",
             "Une configuration, ce sont les réglages du RAG à un instant donné : découpage, modèle d'embeddings, recherche (k, mots-clés), reranker, modèle de génération, prompt. "
             "Le service les lit dans ce que le RAG déclare. On les change dans le RAG, jamais dans le service. Une évaluation, une configuration : changer un seul réglage donne une nouvelle configuration, que l'on peut comparer.")
conteneur(s, L, 1.5, W, 2.5, "Un RAG, avec ses réglages")
for i, (a, b) in enumerate([("Découpage", "par section"), ("Embeddings", "modèle de vecteurs"), ("Recherche", "k, mots-clés"),
                            ("Reclassement", "reranker"), ("Génération", "modèle, réflexion"), ("Prompt", "consigne, citations")]):
    x = 0.65 + i * 2.07
    noeud(s, x, 2.1, 1.75, 1.5, [a, b], "bc" if i % 2 == 0 else "oc", sz=13)
    if i < 5:
        fleche(s, x + 1.75, 2.85, x + 2.07, 2.85)
noeud(s, L, 4.3, 3.3, 1.2, ["Configuration A", "k = 3"], "bc", sz=14)
noeud(s, 5.0, 4.3, 3.3, 1.2, ["Configuration B", "un seul réglage change"], "oc", sz=14)
noeud(s, 9.7, 4.3, 3.03, 1.2, ["kit comparer", "l'écart est-il réel ?"], "essentiel", sz=14)
fleche(s, L + 3.3, 4.9, 5.0, 4.9)
fleche(s, 8.3, 4.9, 9.7, 4.9)
texte(s, L, 5.8, W, 0.7, "Les réglages sont déclarés par le RAG : on les change dans le RAG, jamais dans le service. **Une évaluation, une configuration.**", sz=14)

s = nouvelle("Ce que fait l'application", "Quatre endroits où l'on évalue, dans l'ordre",
             "Quatre vérifications, dans l'ordre : l'ingestion, la recherche, la réponse, le bout en bout. Pour chacune : ce qu'on vérifie, comment, et avec quoi. "
             "Une réponse fausse se localise en remontant les niveaux : mal lu, mal retrouvé, ou mal répondu.")
cols = [("1 · Ingestion", "le RAG a-t-il bien lu les documents ?", "passages du métier retrouvés dans les chunks", "rapidfuzz, jiwer (OCR)"),
        ("2 · Recherche", "le bon chunk est-il ramené, sans document interdit ?", "les k chunks ramenés comparés aux passages", "règles de réussite, droits"),
        ("3 · Réponse", "juste, fidèle, et sait dire « je ne sais pas » ?", "réponse comparée à la réponse attendue", "juge LLM, Ragas, script"),
        ("4 · Bout en bout", "bon là où ça compte, rapide, pas cher ?", "score pondéré : fréquence × gravité", "temps et coût mesurés")]
for i, (t, q, c, a) in enumerate(cols):
    x = L + i * (cw + g)
    rect(s, x, 1.5, cw, 0.6, BF)
    texte(s, x + 0.2, 1.5, cw - 0.4, 0.6, t, sz=15, couleur=BLANC, gras=True, anchor=MSO_ANCHOR.MIDDLE, apres=0)
    rect(s, x, 2.1, cw, 3.45, BC if i % 2 == 0 else OC)
    texte(s, x + 0.2, 2.3, cw - 0.4, 3.2, [f"**Vérifie :** {q}", f"**Comment :** {c}", f"**Avec :** {a}"], sz=14, apres=12)
    if i < 3:
        fleche(s, x + cw + 0.02, 1.8, x + cw + g - 0.02, 1.8)
bandeau(s, 5.75, 0.75, "**Lecture :** chaque niveau a sa question ; une réponse fausse se localise en remontant les niveaux.")

# ===================================== B. COMMENT ELLE SE BRANCHE =====================================
s = nouvelle("Comment elle se branche", "Pour la brancher : un corpus annoté et quatre endpoints",
             "Brancher un RAG demande trois choses : un corpus annoté, écrit par le métier ; quatre endpoints, ajoutés à côté du RAG ; et son adresse, déclarée dans config/kit.yaml. "
             "Le service ne connaît pas le code du RAG, et le RAG ne connaît pas le service : ils se parlent par ces quatre adresses.")
schema_services(s)
bloc(s, L, 4.4, bw, 1.9, "1 · Le corpus annoté", ["Écrit par le métier : les documents et un fichier Excel"], "bc", puces=False)
bloc(s, L + bw + bg, 4.4, bw, 1.9, "2 · Quatre endpoints", ["Ajoutés à côté du RAG, à une adresse web"], "oc", puces=False)
bloc(s, L + 2 * (bw + bg), 4.4, bw, 1.9, "3 · Son adresse", ["Déclarée dans config/kit.yaml, rubrique rag"], "bc", puces=False)

s = nouvelle("Ce dont on a besoin : le corpus", "Pourquoi un corpus : sans bonne réponse, pas de score",
             "Le corpus se compose de deux choses : les documents que le RAG doit lire, et un fichier Excel rempli par le métier, avec pour chaque question la bonne réponse et le passage exact où elle se trouve. "
             "Le RAG ne reçoit que les documents, jamais l'Excel. Le passage exact permet de savoir d'où vient une erreur : lecture, recherche ou réponse.")
noeud(s, L, 1.55, 3.4, 0.95, ["Les documents", "tels que dans leur source"], "bc", sz=14)
noeud(s, L, 2.95, 3.4, 0.95, ["Le fichier Excel du métier", "question · réponse · passage"], "oc", sz=14)
noeud(s, 5.6, 1.55, 2.4, 0.95, "Le RAG", "bc", sz=15)
noeud(s, 9.2, 2.1, 3.53, 1.2, "Service d'évaluation", "essentiel", sz=15)
fleche(s, L + 3.4, 2.025, 5.6, 2.025)
fleche(s, 8.0, 2.025, 9.2, 2.45)
fleche(s, L + 3.4, 3.425, 9.2, 2.95)
texte(s, 4.0, 1.6, 1.6, 0.35, "documents", sz=12, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
texte(s, 5.0, 3.5, 3.8, 0.35, "jamais envoyé au RAG", sz=12, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
texte(s, L, 4.1, W, 0.4, "**Pourquoi un passage exact ?** Quand le RAG se trompe, il y a trois causes possibles :", sz=14)
noeud(s, L, 4.75, 2.8, 1.2, ["Réponse fausse", "d'où vient l'erreur ?"], "essentiel", sz=14)
for i, (t, gen) in enumerate([("Il a mal lu le document : problème d'ingestion", "bc"), ("Il n'a pas retrouvé le bon morceau : problème de recherche", "oc"),
                              ("Il l'a retrouvé mais a mal répondu : problème de réponse", "bc")]):
    y = 4.55 + i * 0.68
    noeud(s, 4.6, y, 8.13, 0.55, t, gen, sz=13)
    fleche(s, L + 2.8, 5.35, 4.6, y + 0.275)

s = nouvelle("Ce dont on a besoin : le corpus", "Comment le corpus est construit : six étapes",
             "Le métier construit le corpus en six étapes : préparer les listes, choisir les documents, écrire les questions avec les mots des utilisateurs, relever les passages exacts, retaper quelques pages scannées, puis contrôler. "
             "Il le fait sur les documents tels qu'ils sont dans leur source : le corpus ne dépend d'aucun choix technique du RAG, il sert donc à évaluer n'importe quel RAG.")
etp = [("1 · Préparer", "Types de documents, sources, profils d'accès"), ("2 · Choisir", "10 documents par type : 8 au hasard, 2 choisis"),
       ("3 · Écrire", "Les questions, avec les mots des utilisateurs"), ("4 · Relever", "Le passage exact copié-collé, et la réponse attendue"),
       ("5 · Retaper", "20 pages scannées, pour mesurer l'OCR"), ("6 · Contrôler", "Tableau de bord « OK », 10 questions relues")]
ew, eg = 1.8, (W - 6 * 1.8) / 5
for i, (t, d) in enumerate(etp):
    x = L + i * (ew + eg)
    rect(s, x, 1.5, ew, 0.65, BF)
    texte(s, x + 0.15, 1.5, ew - 0.3, 0.65, t, sz=13, couleur=BLANC, gras=True, anchor=MSO_ANCHOR.MIDDLE, apres=0)
    rect(s, x, 2.15, ew, 2.3, BC if i % 2 == 0 else OC)
    texte(s, x + 0.15, 2.3, ew - 0.3, 2.1, d, sz=14)
    if i < 5:
        fleche(s, x + ew + 0.02, 1.825, x + ew + eg - 0.02, 1.825)
bandeau(s, 4.7, 0.85, "**Qui fait quoi :** le métier fait les six étapes ; l'équipe technique contrôle, importe le fichier et relie chaque passage au RAG.")
texte(s, L, 5.7, W, 0.6, "**Configuration minimale :** 10 documents par type, 50 questions (environ 1 sur 3 réservée à la décision), 20 pages scannées retapées.", sz=14)

s = nouvelle("Ce dont on a besoin : le corpus", "Le corpus doit couvrir les cas où un RAG se trompe",
             "Le corpus ne se contente pas de questions faciles : il contient exprès les cas où un RAG se trompe. Chaque cas est annoté, donc chacun se mesure à part et une moyenne ne cache pas un point faible.")
tableau(s, L, 1.5, W, ["Cas à annoter", "Ce que ça teste"],
        [["Document réservé à un profil", "le RAG ne ramène jamais un document interdit : fuite de droits"],
         ["Document remplacé par une version récente", "le RAG ne cite pas l'ancienne version : passage piège"],
         ["Fiche de GED", "la « page » est le nom du champ : un chunk par fiche suffit"],
         ["Question sans réponse dans les documents", "le RAG dit « je ne sais pas » au lieu d'inventer"],
         ["Question non accessible à ce profil", "le RAG ne tire rien d'un document interdit"],
         ["Plusieurs passages à combiner, synthèse", "le RAG retrouve tous les passages, ou couvre tous les thèmes"]],
        [5.0, 7.1], sz=13, h_ligne=0.5, h_tete=0.45)
bandeau(s, 5.15, 0.8, "**Lecture :** chaque cas annoté se mesure à part : une moyenne ne cache pas un point faible.")

s = nouvelle("Les points d'entrée", "Quatre endpoints : le service appelle, le RAG répond",
             "Le service appelle quatre adresses du RAG. Un : ingérer, il envoie les documents. Deux : montrer l'index, le RAG rend ses chunks, ses pages lues et sa version. "
             "Trois : rechercher, une question et un profil, le RAG rend les k chunks retrouvés. Quatre : répondre, le RAG rend sa réponse, ses sources, et s'il s'abstient.")
noeud(s, L, 1.5, 3.0, 0.7, "Service d'évaluation", "essentiel", sz=14)
noeud(s, 9.73, 1.5, 3.0, 0.7, "Le RAG", "bc", sz=14)
trait(s, 2.1, 2.2, 2.1, 6.45)
trait(s, 11.23, 2.2, 11.23, 6.45)
for i, (a, b) in enumerate([("① POST /ingerer", "le service envoie les documents · le RAG les range à part et répond « fait »"),
                            ("② GET /index", "le RAG rend ses chunks, les pages lues et sa version"),
                            ("③ POST /rechercher", "question et profil · le RAG rend les k chunks retrouvés, dans l'ordre"),
                            ("④ POST /repondre", "question et profil · le RAG rend réponse, sources citées, abstention, durée, coût")]):
    y = 2.95 + i * 1.0
    fleche(s, 2.2, y, 11.13, y)
    texte(s, 2.4, y - 0.42, 8.6, 0.35, a, sz=14, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
    texte(s, 2.4, y + 0.08, 8.6, 0.35, b, sz=13, align=PP_ALIGN.CENTER)

s = nouvelle("Les points d'entrée", "Brancher : une adresse dans kit.yaml, des endpoints à part",
             "Côté service : l'adresse du RAG se déclare dans config/kit.yaml, rubrique rag. Côté RAG : les endpoints s'ajoutent dans un dossier à part, ils se servent du RAG et jamais l'inverse. "
             "Si on les supprime, le RAG marche toujours en production. Un RAG dans un autre langage ouvre les mêmes quatre adresses avec les mêmes champs.")
conteneur(s, L, 1.5, 4.7, 2.3, "Service d'évaluation")
noeud(s, L + 0.2, 1.95, 4.3, 1.55, ["config/kit.yaml", "rag : adresse : http://…:8100"], "bc", sz=14)
conteneur(s, 7.0, 1.5, 5.73, 2.3, "Votre RAG")
noeud(s, 7.2, 1.95, 2.6, 1.55, ["Les 4 endpoints", "dossier à part"], "oc", sz=14)
noeud(s, 10.2, 1.95, 2.35, 1.55, ["Le RAG", "tel qu'en production"], "bc", sz=13)
fleche(s, 5.3, 2.725, 7.2, 2.725)
fleche(s, 9.8, 2.725, 10.2, 2.725)
texte(s, 5.3, 2.3, 1.7, 0.35, "appelle", sz=12, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
tableau(s, L, 4.05, W, ["Règle", "Pourquoi"],
        [["Documents rangés à part de la production", "évaluer sans toucher à la production"],
         ["Le RAG ne reçoit jamais les annotations", "l'évaluation ne triche pas"],
         ["Chaque question est posée avec son profil", "tester les droits d'accès"],
         ["Le même k pour toutes les questions", "comparer les questions entre elles"]],
        [6.4, 5.7], sz=13, h_ligne=0.5, h_tete=0.45)

# ===================================== C. OÙ L'ON ÉVALUE =====================================
s = nouvelle("Niveau 1 · Ingestion", "Niveau 1 : le RAG a-t-il bien lu les documents ?",
             "Au niveau 1, on ne pose aucune question au RAG. On regarde ce qu'il a retenu, via l'endpoint 2, et on cherche chaque passage du métier dans ses chunks : même référence, même page, texte qui ressemble. "
             "Un passage non rattaché est perdu pour le RAG, aucun réglage de la recherche ne le retrouvera ; le service le liste avec sa cause probable.")
noeud(s, L, 1.5, 3.4, 0.95, "Les documents", "bc", sz=14)
noeud(s, 4.97, 1.5, 3.4, 0.95, ["Lecture et découpage", "texte, OCR, tableaux, images"], "bc", sz=13)
noeud(s, 9.33, 1.5, 3.4, 0.95, ["Chunks + métadonnées", "endpoint ②"], "oc", sz=14)
fleche(s, L + 3.4, 1.975, 4.97, 1.975)
fleche(s, 8.37, 1.975, 9.33, 1.975)
noeud(s, L, 3.15, 3.4, 0.95, ["Passage du métier", "copié-collé dans l'Excel"], "oc", sz=14)
noeud(s, 9.33, 3.15, 3.4, 0.95, ["Rattachement", "même référence, même page, texte proche"], "essentiel", sz=13)
fleche(s, 11.03, 2.45, 11.03, 3.15)
fleche(s, L + 3.4, 3.625, 9.33, 3.625)
bloc(s, L, 4.3, 5.95, 1.6, "Ce qu'on mesure",
     ["Passages retrouvés dans un chunk", "Chunks bien étiquetés, erreur de lecture des scans"], "bc")
bloc(s, L + 6.18, 4.3, 5.95, 1.6, "Avec quoi",
     ["rapidfuzz : ressemblance des textes", "jiwer : taux d'erreur de l'OCR"], "oc")
bandeau(s, 6.05, 0.5, "**Se lit :** « X passages du métier sur N se retrouvent dans un chunk »")

s = nouvelle("Niveau 2 · Recherche", "Niveau 2 : la recherche ramène-t-elle le bon passage ?",
             "Au niveau 2, on pose chaque question avec son profil et on regarde les k chunks ramenés avant toute génération : le bon est-il dedans, et aucun ne vient-il d'un document interdit ? "
             "La règle de réussite dépend de la colonne « La réponse est dans » du corpus. Une seule fuite de droits suffit à échouer.")
noeud(s, L, 1.5, 2.3, 0.95, ["Question", "et profil"], "oc", sz=14)
noeud(s, 3.4, 1.5, 2.8, 0.95, ["Recherche", "droits filtrés"], "essentiel", sz=14)
fleche(s, L + 2.3, 1.975, 3.4, 1.975)
fleche(s, 6.2, 1.975, 6.7, 1.975)
for i in range(5):
    noeud(s, 6.7 + i * 1.05, 1.5, 0.95, 0.95, str(i + 1), "essentiel" if i == 2 else "bc", sz=15)
texte(s, 6.7, 2.52, 5.15, 0.3, "les k chunks ramenés, dans l'ordre", sz=11, couleur=LEG, ital=True, align=PP_ALIGN.CENTER)
tableau(s, L, 2.95, W, ["La réponse est dans…", "La question est réussie quand…"],
        [["Un seul passage", "un chunk lié à ce passage est dans les k premiers"],
         ["Plusieurs passages, un seul suffit", "un chunk lié à l'un d'eux est dans les k premiers"],
         ["Plusieurs passages à combiner", "un chunk lié à chacun d'eux est dans les k premiers"],
         ["Synthèse, ou pas de réponse", "non comptée à ce niveau (sauf pour la fuite de droits)"]],
        [4.0, 8.1], sz=13, h_ligne=0.46, h_tete=0.42)
bandeau(s, 5.4, 0.55, "**Fuite de droits :** une seule suffit à échouer, quel que soit le reste.", "essentiel")
texte(s, L, 6.05, W, 0.5, "**Se lit :** « pour X questions sur N, la recherche ramène le passage qui contient la réponse »", sz=14)

s = nouvelle("Niveau 3 · Réponse", "Niveau 3 : la réponse est notée par trois acteurs",
             "Trois acteurs notent la réponse. Un script du service note ce qui est mécanique : l'abstention, les citations, les valeurs et les calculs. "
             "Un juge, un modèle de langage, avec Ragas, note l'exactitude, la complétude des listes, la fidélité et la synthèse. Le métier relit les cas douteux et vérifie le juge.")
noeud(s, L, 2.4, 3.0, 1.7, ["Réponse du RAG", "et chunks cités"], "bc", sz=14)
for i, (t, d, gen) in enumerate([("Le script du service", "abstention · citations · valeurs et calculs", "bc"),
                                 ("Le juge, un modèle de langage, et Ragas", "exactitude · listes complètes · fidélité · synthèse", "oc"),
                                 ("Le métier", "relit les cas douteux · vérifie le juge", "bc")]):
    y = 1.5 + i * 1.5
    noeud(s, 4.5, y, 8.23, 1.2, [t, d], gen, sz=14)
    fleche(s, L + 3.0, 3.25, 4.5, y + 0.6)
bandeau(s, 6.0, 0.55, "**Se lit :** « X affirmations sur 100 des réponses se trouvent dans les documents ramenés »")

s = nouvelle("Niveau 3 · Réponse", "Le juge note chaque point clé : présent, absent, contredit",
             "Le juge reçoit la question, la réponse de référence, les points clés et la réponse du RAG, avec la même consigne pour tous les projets, à température 0 et en JSON strict. "
             "Le service recalcule le verdict à partir des statuts. Avant de se fier au juge, on vérifie qu'il note comme le métier : 30 réponses, 90 % d'accord requis.")
bloc(s, L, 1.5, 4.2, 2.1, "Ce que reçoit le juge", ["La question", "La réponse de référence", "Les points clés attendus", "La réponse du RAG"], "bc")
noeud(s, 5.3, 1.8, 2.4, 1.5, ["Juge", "température 0", "JSON strict"], "essentiel", sz=14)
fleche(s, L + 4.2, 2.55, 5.3, 2.55)
fleche(s, 7.7, 2.55, 8.3, 2.55)
bloc(s, 8.3, 1.5, 4.43, 2.1, "Ce qu'il rend", ["Par point clé : présent, absent ou contredit", "Un verdict : juste, partielle ou fausse"], "oc")
tableau(s, L, 3.85, W, ["Verdict", "Quand"],
        [["Juste", "tous les points clés sont présents et rien n'est contredit"],
         ["Partielle", "au moins un point clé est présent, et rien n'est contredit"],
         ["Fausse", "dans tous les autres cas"]], [2.2, 9.9], sz=13, h_ligne=0.4, h_tete=0.4)
bandeau(s, 5.55, 0.95, "**Vérification :** le métier note 30 réponses sans voir la note du juge ; il faut 90 % d'accord, sinon on précise le prompt ou on change de modèle.")

s = nouvelle("Niveau 4 · Bout en bout", "Niveau 4 : le RAG tient-il sur les questions qui comptent ?",
             "Le poids d'une question est sa fréquence multipliée par la gravité d'une erreur : une erreur fréquente et grave pèse neuf fois plus qu'une erreur rare et sans gravité. "
             "Le score pondéré dit ce que vivront les utilisateurs. On mesure aussi le temps de réponse et le coût par question.")
tableau(s, L, 1.5, 7.0, ["Fréq. × gravité", "faible (1)", "moyenne (2)", "forte (3)"],
        [["fréquente (3)", "3", "6", "9"], ["occasionnelle (2)", "2", "4", "6"], ["rare (1)", "1", "2", "3"]],
        [2.4, 1.4, 1.8, 1.4], sz=14, h_ligne=0.55, h_tete=0.5, centre=(1, 2, 3))
bloc(s, 7.8, 1.5, 4.93, 2.15, "Ce qu'on mesure",
     ["Le score pondéré", "Le temps de réponse : médiane et 95 %", "Le coût par question"], "oc")
bloc(s, L, 3.95, W, 1.45, "Règle d'abstention dans le score",
     ["Sans réponse ou interdite : s'abstenir est juste, répondre est faux", "Avec réponse : s'abstenir est faux"], "bc")
bandeau(s, 5.65, 0.8, "**Se lit :** « X réponses justes sur 100, en comptant davantage les questions fréquentes et graves »")

s = nouvelle("Lire les scores", "Un score se lit en une phrase, avec sa fourchette",
             "Chaque score a trois choses : le résultat avec sa fourchette, qui dit où se trouve le vrai résultat avec beaucoup plus de questions, une phrase que le métier comprend, et un code pour retrouver le calcul. "
             "Si la fourchette contient le repère, on ne peut pas conclure. Deux jeux de questions : celles de réglage, et les réservées, jamais utilisées pour régler le RAG.")
rect(s, L, 1.5, 6.4, 2.45, OC)
texte(s, L + 0.3, 1.65, 5.8, 0.7, "X %  (entre A et B %)", sz=28, couleur=BF, gras=True)
texte(s, L + 0.3, 2.45, 5.8, 0.9, "Pour X questions sur N, la recherche ramène le passage qui contient la réponse.", sz=15)
texte(s, L + 0.3, 3.4, 5.8, 0.35, "code du score, pour retrouver le calcul : n2_reussite_k", sz=11, couleur=LEG, ital=True)
bloc(s, 7.2, 1.5, 5.53, 2.45, "Comment le lire",
     ["Le résultat, avec sa fourchette à 95 %", "Fourchette qui contient le repère : pas de conclusion", "Moins de 10 questions : une tendance"], "bc")
bloc(s, L, 4.2, 5.95, 2.3, "Questions de réglage", ["L'équipe technique règle le RAG dessus", "Environ 2 questions sur 3"], "bc")
bloc(s, L + 6.18, 4.2, 5.95, 2.3, "Questions réservées", ["Les scores clés présentés au métier", "Jamais utilisées pour régler le RAG"], "oc")

s = nouvelle("Lire les scores", "Comparer deux configurations : l'écart est-il réel ?",
             "On compare deux configurations évaluées sur le même corpus, avec un seul réglage qui change. Un écart plus petit que la marge d'erreur ne prouve rien. "
             "Le test de McNemar regarde les questions gagnées et perdues : au-dessus de 0,05, le hasard n'est pas exclu. Le service ne décide pas : il écrit chaque score en une phrase, et le métier tranche.")
noeud(s, L, 1.55, 2.8, 0.9, "Configuration A", "bc", sz=14)
noeud(s, L, 2.85, 2.8, 0.9, "Configuration B", "oc", sz=14)
noeud(s, 4.3, 1.8, 2.6, 1.7, ["kit comparer", "mêmes questions", "un seul réglage change"], "essentiel", sz=14)
fleche(s, L + 2.8, 2.0, 4.3, 2.3)
fleche(s, L + 2.8, 3.3, 4.3, 3.0)
noeud(s, 8.0, 1.55, 4.73, 0.9, ["Écart plus grand que la marge ?", "alors il est réel"], "oc", sz=13)
noeud(s, 8.0, 2.85, 4.73, 0.9, ["Question par question", "gagnées, perdues, test de McNemar"], "bc", sz=13)
fleche(s, 6.9, 2.3, 8.0, 2.0)
fleche(s, 6.9, 3.0, 8.0, 3.3)
bandeau(s, 4.1, 0.8, "**Message essentiel :** une question grave perdue est une régression, même si la moyenne monte.", "essentiel")
bloc(s, L, 5.1, W, 1.4, "Qui décide ?",
     ["Le service ne décide pas : le métier tranche, à la lecture des scores. Les repères (par exemple 90 %) aident à lire, ils ne décident pas."],
     "oc", puces=False)

s = nouvelle("Suite", "Ce qui est couvert, et ce qui reste à faire",
             "Conclusion : la configuration minimale est en place et couvre les quatre niveaux. La suite est la configuration recommandée, et l'évaluation d'un graphe pour un RAG qui en aurait un.")
bloc(s, L, 1.5, bw, 3.4, "Couvert : minimal",
     ["Corpus annoté et import contrôlé", "Quatre endpoints", "Quatre niveaux d'évaluation", "Juge et vérification du juge", "Comparaison de deux configurations"], "bc")
bloc(s, L + bw + bg, 1.5, bw, 3.4, "À venir : recommandée",
     ["nDCG, second avis de fidélité", "Marge par rééchantillonnage", "Suivi du RAG en production"], "oc")
bloc(s, L + 2 * (bw + bg), 1.5, bw, 3.4, "Pour un RAG à graphe",
     ["Conformité à l'ontologie", "Justesse des relations", "Contrôles prévus dans le service"], "bc")
bandeau(s, 5.2, 0.75, "**Plus tard :** évaluer un graphe, avec des questions qui demandent de suivre des liens.", "plus_tard")


# --- Ordre final : couverture, diapositives, dos de couverture ------------------------
ids = list(lst)
dos = ids[1]          # le dos de couverture du modèle était 2e dans la liste après suppression
lst.remove(dos)
lst.append(dos)
prs.part.rename_slide_parts([sid.rId for sid in lst])

prs.core_properties.title = "Évaluer un RAG de bout en bout"
prs.save(str(SORTIE))
print(f"{len(prs.slides)} diapositives -> {SORTIE}")

