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
SORTIE = Path(__file__).with_name("Evaluer_un_RAG_de_bout_en_bout.pptx")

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


def bloc(s, x, y, w, h, titre, lignes, style="bc", sz=14, puces=True):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    texte(s, x + 0.25, y + 0.15, w - 0.5, 0.4, titre, sz=14, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 0.62, w - 0.5, h - 0.75, lignes, sz=sz, couleur=cx, puces=puces)


def bloc_tranche(s, x, y, w, h, choix, lignes, etiquette="Tranché", style="tranche"):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    texte(s, x + 0.25, y + 0.15, w - 0.5, 0.3, etiquette, sz=12, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 0.5, w - 0.5, 1.0, choix, sz=18, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 1.65, w - 0.5, h - 1.8, lignes, sz=14, couleur=cx)


def bandeau(s, y, h, t, genre="lecture"):
    fond, cx, cg = {"essentiel": (OF, BLANC, BLANC), "lecture": (BC, NOIR, BF),
                    "plus_tard": (GF, GT, GT)}[genre]
    rect(s, L, y, W, h, fond)
    texte(s, L + 0.25, y, W - 0.5, h, t, sz=13, couleur=cx, cgras=cg, anchor=MSO_ANCHOR.MIDDLE, apres=0)


def legende(s, y, t, x=L, w=W):
    texte(s, x, y, w, 0.3, t, sz=10, couleur=LEG, ital=True)


def carte(s, x, y, w, h, glyphe, titre, t, style="bc"):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    p = rect(s, x + 0.25, y + 0.25, 0.55, 0.55, BF if style != "tranche" else BLANC, forme=MSO_SHAPE.OVAL)
    tf = p.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    runs(tf.paragraphs[0], glyphe, 16, BLANC if style != "tranche" else OF, gras=True)
    texte(s, x + 0.25, y + 1.0, w - 0.5, 0.45, titre, sz=16, couleur=ct, gras=True)
    texte(s, x + 0.25, y + 1.5, w - 0.5, h - 1.6, t, sz=12, couleur=cx)


def chiffre(s, x, y, w, h, nombre, phrase, style="bc", grand=36):
    fond, ct, cx = STYLES[style]
    rect(s, x, y, w, h, fond)
    texte(s, x + 0.25, y + 0.12, w - 0.5, 0.8, nombre, sz=grand, couleur=BF, gras=True)
    texte(s, x + 0.25, y + 0.12 + grand / 72 * 1.35, w - 0.5, h - 0.9, phrase, sz=12, couleur=NOIR)


def noeud(s, x, y, w, h, t, genre="bc", sz=12):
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
remplacer(textes[1], "Méthode, service et résultats sur un RAG d'exemple", 26)
auteur = copy.deepcopy(textes[1].text_frame.paragraphs[0]._p)
textes[1].text_frame._txBody.append(auteur)
runs_a = auteur.findall(qn("a:r"))[0]
runs_a.find(qn("a:t")).text = "Florian Horellou · décembre 2026"
runs_a.find(qn("a:rPr")).set("sz", "1800")
poser_notes(couv,
    "Présentation d'une quarantaine de minutes : un service qui évalue n'importe quel RAG sur quatre niveaux, "
    "et ses résultats sur un RAG d'exemple. Public averti : on ne réexplique pas le RAG, on entre dans la méthode.")

# =====================================================================================
# 1. CADRAGE
# =====================================================================================
s = nouvelle("Cadrage", "Un RAG se valide niveau par niveau, pas à l'impression",
             "Une réponse fausse peut venir de n'importe quel niveau. On évalue dans l'ordre pour localiser la panne, "
             "pas seulement pour noter. Les chiffres du bas sont ceux du jeu d'essai utilisé tout au long de la présentation.")
cw, g = 2.85, (W - 4 * 2.85) / 3
for i, (t, d) in enumerate([("Ingestion", "Rien ne s'est perdu en lisant et en découpant les documents."),
                            ("Recherche", "Le bon passage est ramené, jamais un document interdit."),
                            ("Réponse", "Juste, fidèle aux documents, et sait dire « je ne sais pas »."),
                            ("Bout en bout", "Bon sur les questions qui comptent, assez rapide, pas trop cher.")]):
    carte(s, L + i * (cw + g), 1.5, cw, 2.15, str(i + 1), t, d, "bc" if i % 2 == 0 else "oc")
bandeau(s, 3.85, 0.6, "**Lecture :** les niveaux s'évaluent dans l'ordre : une réponse fausse vient souvent d'un passage perdu en amont.")
texte(s, L, 4.75, W, 0.3, "**Le jeu d'essai de cette présentation :** un RAG vectoriel simple, évalué sur un corpus fictif de maintenance électrique", sz=12)
for i, (n, d) in enumerate([("50", "documents : procédures, comptes rendus, notes techniques"),
                            ("60", "questions, dont 20 réservées à la décision"),
                            ("97", "passages annotés, copiés-collés des documents"),
                            ("20", "pages scannées retapées pour mesurer l'OCR")]):
    chiffre(s, L + i * (cw + g), 5.2, cw, 1.3, n, d, "bc" if i % 2 == 0 else "oc", grand=30)

s = nouvelle("Cadrage", "Le service mesure, le métier décide",
             "Message clé de la présentation : le service ne rend aucun feu vert. Il écrit chaque score en une phrase que le métier "
             "comprend, et c'est le métier qui tranche à leur lecture. Un seuil fixé à l'avance se discute mal.")
bandeau(s, 1.5, 0.65, "**Message essentiel :** le service ne décide pas de la mise en production ; il donne des scores, chacun écrit en une phrase.", "essentiel")
bw = 3.9
bg = (W - 3 * bw) / 2
bloc(s, L, 2.4, bw, 3.3, "Le service d'évaluation",
     ["Importe le corpus annoté par le métier", "Appelle lui-même le RAG", "Calcule les scores des quatre niveaux",
      "Écrit un rapport lisible, RAPPORT.md"], "bc")
bloc(s, L + bw + bg, 2.4, bw, 3.3, "Le métier",
     ["Écrit les questions, les réponses, les passages", "Note 30 réponses pour vérifier le juge",
      "Relit les réponses douteuses", "Décide, à la lecture des scores"], "oc")
bloc_tranche(s, L + 2 * (bw + bg), 2.4, bw, 3.3, "Pas de seuil automatique",
             "Le métier juge mieux devant les chiffres et les questions ratées qu'avec un seuil fixé à l'avance.")

# =====================================================================================
# 2. ARCHITECTURE
# =====================================================================================
s = nouvelle("Architecture", "Deux services indépendants, reliés par quatre endpoints",
             "Le service d'évaluation ne connaît pas le code du RAG, et inversement. Ils se parlent par quatre adresses web de forme fixe : "
             "n'importe quel RAG, dans n'importe quel langage, peut s'y brancher.")
conteneur(s, L, 1.5, 4.7, 2.55, "Service d'évaluation")
noeud(s, L + 0.2, 1.95, 1.7, 0.75, "Corpus annoté", "oc")
noeud(s, L + 0.2, 3.05, 1.7, 0.75, "RAPPORT.md", "oc")
noeud(s, 3.1, 1.95, 1.9, 1.85, ["Les quatre", "évaluations"], "essentiel", sz=14)
fleche(s, L + 1.9, 2.325, 3.1, 2.325)
fleche(s, 3.1, 3.425, L + 1.9, 3.425)
conteneur(s, 8.7, 1.5, 4.03, 2.55, "Votre RAG")
noeud(s, 8.95, 1.95, 3.53, 1.85, ["Quatre endpoints", "① ingérer · ② montrer l'index", "③ rechercher · ④ répondre"], "bc")
fleche(s, 5.0, 2.55, 8.95, 2.55)
fleche(s, 8.95, 3.55, 5.0, 3.55)
texte(s, 5.05, 2.15, 3.85, 0.35, "① documents · ③ ④ questions", sz=11, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
texte(s, 5.05, 3.15, 3.85, 0.35, "② index · ③ recherches · ④ réponses", sz=11, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
bloc(s, L, 4.3, 6.9, 2.2, "Les quatre endpoints",
     ["**① ingérer :** le service envoie ses documents", "**② montrer l'index :** version, chunks, pages lues",
      "**③ rechercher :** les chunks retrouvés pour une question", "**④ répondre :** réponse, sources, abstention"], "bc")
bloc(s, 7.7, 4.3, 5.03, 2.2, "Pourquoi des endpoints",
     ["N'importe quel RAG, dans n'importe quel langage", "Le service ne lit jamais le code du RAG",
      "Un contrat de fichiers fixe les champs échangés"], "oc")

s = nouvelle("Architecture", "Le RAG reçoit les documents, jamais les annotations",
             "Point de méthode : le service envoie lui-même ses documents, donc il sait exactement ce que le RAG a reçu. "
             "C'est ce qui permet d'évaluer l'ingestion. Le RAG range ces documents à part de sa production.")
etapes(s, 1.5, 0.55, 2.7, [
    ("Le service envoie", ["Les documents du corpus : fichiers ou fiches de GED", "Les questions, une par une",
                           "Jamais la bonne réponse, ni les passages annotés"]),
    ("Le RAG ingère", ["Range les documents à part de sa production", "Découpe en chunks",
                       "Garde sur chaque chunk les cinq métadonnées"]),
    ("Le service lit", ["② l'index : version, chunks, pages lues", "③ les recherches, ④ les réponses et leurs sources",
                        "Compare à ce que le métier a annoté"])], en_cours=0)
bandeau(s, 4.95, 0.65, "**Lecture :** le service sait exactement ce que le RAG a reçu : c'est ce qui rend l'évaluation de l'ingestion possible.")
legende(s, 5.8, "Les cinq métadonnées : référence du document, version, page, type d'élément, droits d'accès.")

s = nouvelle("Architecture", "Une évaluation correspond à une configuration du RAG",
             "Une configuration, ce sont les réglages du RAG à un instant donné. Ils se changent dans le RAG, jamais dans le service : "
             "le service lit ce que le RAG déclare et nomme l'évaluation d'après ces réglages. Un run, une configuration.")
bloc(s, L, 1.5, 5.4, 2.4, "Un run, une configuration",
     ["Les réglages sont déclarés par le RAG (endpoint ②)", "Le nom de l'évaluation en est tiré",
      "Exemple : rag-exemple-vectoriel-k5-5954e822"], "bc")
bloc(s, L, 4.1, 5.4, 2.4, "Pour tester un autre réglage",
     ["Le changer dans le RAG, jamais dans le service", "Relancer le RAG, puis kit evaluer",
      "kit comparer met les deux évaluations côte à côte"], "oc")
tableau(s, 6.3, 1.5, 6.43, ["Réglage", "Valeur de l'exemple"],
        [["Type de recherche", "vectorielle, avec mots-clés"], ["Chunks ramenés (k)", "5"],
         ["Découpage", "sections-1"], ["Modèle d'embeddings", "embed"], ["Modèle de génération", "gemma-4-e4b"],
         ["Version du prompt", "1.0"], ["Reclassement (reranker)", "aucun"]], [2.4, 3.2], h_ligne=0.5, h_tete=0.45)
legende(s, 5.6, "Source : RAPPORT.md de l'évaluation rag-exemple-vectoriel-k5-5954e822.", x=6.3, w=6.43)

# =====================================================================================
# 3. LE CORPUS ANNOTÉ
# =====================================================================================
s = nouvelle("Corpus annoté", "Le métier annote : question, réponse, passage exact",
             "Le métier remplit un fichier Excel, feuille par feuille. L'essentiel : pour chaque question, la bonne réponse écrite en une à trois phrases, "
             "les points clés attendus, et le passage exact où elle se trouve, copié-collé du document.")
tableau(s, L, 1.5, W, ["Feuille", "Une ligne par…", "Ce que le métier écrit"],
        [["Documents", "document", "référence, titre, type, version, format, criticité, droits d'accès, en vigueur ou remplacé par"],
         ["Questions", "question", "type de réponse, « la réponse est dans », réponse attendue, points clés, difficulté, fréquence, gravité, réservée à la décision"],
         ["Passages", "endroit où se trouve la réponse", "document, page, type d'élément, passage copié-collé, « répond » : entièrement, en partie ou piège"],
         ["Pages OCR", "page scannée retapée", "le texte exact de la page, dans l'ordre de lecture, pour mesurer la qualité de l'OCR"]],
        [1.6, 2.7, 7.8], sz=12, h_ligne=0.72, h_tete=0.45)
bandeau(s, 5.0, 0.62, "**Lecture :** la réponse attendue et les points clés servent au juge ; les passages servent au rattachement et à la recherche.")
legende(s, 5.8, "Le fichier a aussi une feuille Listes, une feuille Définitions et un tableau de bord.")

s = nouvelle("Corpus annoté", "Chaque passage est copié-collé puis rattaché à un chunk",
             "Le rattachement relie chaque passage du métier à un chunk du RAG : même référence de document, même page, puis comparaison des textes. "
             "La règle change selon le type d'élément : un texte scanné tolère les fautes d'OCR, un tableau compare des ensembles de mots.")
noeud(s, L, 1.5, 3.6, 1.0, ["Passage du métier", "document, page, texte copié-collé"], "oc")
noeud(s, 4.7, 1.5, 3.6, 1.0, ["Chunk du RAG", "même référence, même page"], "bc")
noeud(s, 8.8, 1.5, 3.93, 1.0, ["Textes comparés", "après normalisation"], "essentiel")
fleche(s, L + 3.6, 2.0, 4.7, 2.0)
fleche(s, 8.3, 2.0, 8.8, 2.0)
tableau(s, L, 2.8, W, ["Type d'élément", "Le passage est rattaché quand…", "Dans l'exemple"],
        [["Texte ou fiche de GED", "le chunk contient le passage, ou lui ressemble à 95 % au moins", "55 passages"],
         ["Tableau", "le chunk contient les mêmes mots, dans n'importe quel ordre, à 90 % au moins", "27 passages"],
         ["Texte scanné", "une partie du chunk ressemble au passage à 90 % au moins : l'OCR fait des fautes", "10 passages"],
         ["Image ou schéma", "un chunk de type « image ou schéma » existe à cette page", "5 passages"]],
        [2.4, 7.6, 2.1], sz=12, h_ligne=0.46, h_tete=0.45, centre=(2,))
bandeau(s, 5.15, 0.62, "**Lecture :** un passage réparti sur deux chunks qui se suivent est rattaché, mais compté comme coupé.")
legende(s, 5.95, "Normalisation : majuscules, espaces, césures, apostrophes et guillemets ignorés. Seuils réglables.")

s = nouvelle("Corpus annoté", "Droits, versions, fiches de GED : les cas qui piègent",
             "Le corpus est construit pour contenir les cas où un RAG se trompe : document interdit, ancienne version, fiche de base documentaire, "
             "question sans réponse. Chacun est annoté, donc chacun est mesuré séparément.")
for i, (t, d) in enumerate([("Droits", "4 documents réservés au profil « Maintenance » : en ramener un à un autre profil est une fuite."),
                            ("Versions", "1 document remplacé par une version plus récente : citer l'ancienne est un piège."),
                            ("Fiches de GED", "17 fiches : la « page » est le nom du champ ; un chunk par fiche est accepté."),
                            ("Sans réponse", "10 questions sans réponse, 3 non accessibles à leur profil : le RAG doit s'abstenir.")]):
    carte(s, L + i * (cw + g), 1.5, cw, 2.7, str(i + 1), t, d, "bc" if i % 2 == 0 else "oc")
bandeau(s, 4.45, 0.62, "**Lecture :** ces cas sont annotés dans le corpus, donc leurs erreurs ne se noient pas dans une moyenne.")
legende(s, 5.25, "6 passages sont annotés « piège » : le RAG ne doit pas les citer. 5 PDF sont des scans, 28 des PDF natifs.")

s = nouvelle("Corpus annoté", "Une ligne fausse bloque l'import : jamais de demi-import",
             "Choix assumé : un corpus à moitié importé fausserait l'évaluation sans que personne ne s'en aperçoive. "
             "Le service liste toutes les lignes fausses, avec le message pour les corriger, et n'importe rien tant qu'il en reste une.")
bloc(s, L, 1.5, bw, 3.3, "Ce que fait kit importer",
     ["Contrôle chaque ligne du fichier Excel", "Liste toutes les lignes fausses, avec le message à corriger",
      "Écrit la base et exporte le corpus seulement si tout est bon"], "bc")
bloc(s, L + bw + bg, 1.5, bw, 3.3, "Pourquoi tout ou rien",
     ["Un corpus à moitié importé fausserait l'évaluation", "Le métier corrige son fichier, puis réimporte",
      "Un passage garde son identifiant tant que sa ligne ne change pas"], "oc")
bloc_tranche(s, L + 2 * (bw + bg), 1.5, bw, 3.3, "Rien n'est importé tant qu'une ligne est fausse",
             "La liste complète des erreurs est rendue d'un coup.")
bandeau(s, 5.05, 0.65, "**Lecture :** le métier n'a jamais à deviner : chaque rejet dit la ligne et ce qu'il faut corriger.")

# =====================================================================================
# 4. NIVEAU 1 : INGESTION
# =====================================================================================
nw, ng = 2.5, (W - 4 * 2.5) / 3
s = nouvelle("Niveau 1 · Ingestion", "Niveau 1 : rien ne doit se perdre entre document et chunk",
             "Au niveau 1 on ne pose aucune question au RAG : on vérifie ce qu'il a retenu après ingestion. Un passage perdu ici est perdu pour de bon, "
             "aucun réglage de la recherche ne le retrouvera.")
for i, t in enumerate(["Documents sources", "Lecture : texte, OCR, tableaux, images", "Découpage en chunks et métadonnées", "Base du RAG"]):
    noeud(s, L + i * (nw + ng), 1.5, nw, 0.95, t, "bc" if i % 2 == 0 else "oc")
    if i < 3:
        fleche(s, L + i * (nw + ng) + nw, 1.975, L + (i + 1) * (nw + ng), 1.975)
bloc(s, L, 2.8, 5.95, 2.9, "Ce qu'on vérifie",
     ["Tous les documents sont dans la base", "Chaque chunk porte ses métadonnées", "Chaque passage du métier se retrouve dans un chunk",
      "Les scans sont bien lus (erreur de caractères)"], "bc")
bloc(s, L + 6.18, 2.8, 5.95, 2.9, "Si le score est mauvais",
     ["Scans : un meilleur OCR, ou un modèle de vision", "Tableaux : un traitement dédié", "Découpage par section, avec chevauchement",
      "Garder les cinq métadonnées sur chaque chunk"], "oc")
legende(s, 5.9, "Les cinq métadonnées : référence, version, page, type d'élément, droits.")

s = nouvelle("Niveau 1 · Ingestion", "Tous les passages sont rattachés ; l'OCR reste à 15 %",
             "Sur l'exemple, l'ingestion est propre sur les documents natifs : tout est présent, bien étiqueté, rattaché. Le point faible est la lecture des scans : "
             "15 caractères sur 100 sont mal lus. À comparer au repère de 2 % au plus donné par la méthode.")
tableau(s, L, 1.5, W, ["Score", "Résultat", "Ce que ça veut dire"],
        [["Documents présents dans la base", "100 %", "50 documents sur 50 sont dans la base du RAG"],
         ["Étiquettes complètes", "100 %", "534 chunks sur 534 indiquent leur source, leur page et leurs droits"],
         ["Passages du métier retrouvés", "100 %", "61 passages sur 61 se retrouvent dans un chunk"],
         ["Passages coupés en deux", "0 %", "aucun passage n'est coupé entre deux chunks"],
         ["Erreur de lecture des scans (caractères)", "15 %", "sur les pages scannées, 15 caractères sur 100 sont mal lus"],
         ["Erreur de lecture des scans (mots)", "20 %", "sur les pages scannées, 20 mots sur 100 sont mal lus"]],
        [3.6, 1.3, 7.2], sz=12, h_ligne=0.5, h_tete=0.45, centre=(1,), retenue=(4,))
bandeau(s, 5.1, 0.65, "**Lecture :** un passage non rattaché est perdu pour le RAG ; le niveau 1 se lit avant tous les autres.")
legende(s, 5.95, "Source : RAPPORT.md de rag-exemple-vectoriel-k5-5954e822, 40 questions de réglage (corpus de 50 documents).")

s = nouvelle("Niveau 1 · Ingestion", "Un passage non rattaché est listé avec sa cause probable",
             "Dans l'exemple la liste est vide : les 97 passages sont rattachés. Quand elle ne l'est pas, le service dit pourquoi, passage par passage : "
             "soit l'équipe technique corrige l'ingestion, soit le métier corrige la page dans son fichier.")
tableau(s, L, 1.5, 7.9, ["Ce que le service constate", "Cause probable affichée"],
        [["Aucun chunk du document", "document absent de l'index"],
         ["Aucun chunk à cette page, texte trouvé ailleurs", "page mal notée ?"],
         ["Aucun chunk à cette page, texte introuvable", "page perdue à l'extraction, ou mal notée"],
         ["Figure sans chunk de type image", "image ni décrite ni légendée"],
         ["Tableau", "tableau mal extrait : part des mots retrouvés"],
         ["Texte scanné", "OCR : ressemblance au mieux"]],
        [3.9, 4.0], sz=12, h_ligne=0.55, h_tete=0.45)
bloc(s, 8.7, 1.5, 4.03, 1.75, "Dans l'exemple", ["0 passage non rattaché sur 97", "99 liens : 55 exacts, 39 approchés, 5 images"], "bc")
bloc(s, 8.7, 3.45, 4.03, 1.95, "Que faire", ["L'équipe technique corrige l'ingestion", "Ou le métier corrige la page dans son fichier"], "oc")
bandeau(s, 5.65, 0.65, "**Lecture :** la liste sert à décider qui corrige : le RAG, ou le fichier du métier.")

# =====================================================================================
# 5. NIVEAU 2 : RECHERCHE
# =====================================================================================
s = nouvelle("Niveau 2 · Recherche", "Niveau 2 : la recherche ramène-t-elle le bon passage ?",
             "Au niveau 2, pour chaque question, on regarde les k chunks ramenés : le bon est-il dedans, bien classé, "
             "et aucun n'appartient-il à un document interdit au profil de la personne qui pose la question.")
noeud(s, L, 1.5, 2.3, 1.0, ["Question", "et profil"], "oc")
noeud(s, 3.4, 1.5, 2.8, 1.0, ["Recherche hybride", "droits filtrés"], "essentiel")
fleche(s, L + 2.3, 2.0, 3.4, 2.0)
fleche(s, 6.2, 2.0, 6.7, 2.0)
for i in range(5):
    noeud(s, 6.7 + i * 1.05, 1.5, 0.95, 1.0, str(i + 1), "essentiel" if i == 2 else "bc", sz=16)
texte(s, 6.7, 2.62, 5.15, 0.3, "5 chunks ramenés : le bon est en 3e position", sz=11, couleur=LEG, ital=True, align=PP_ALIGN.CENTER)
bloc(s, L, 3.1, 5.95, 2.7, "Ce qu'on vérifie",
     ["Le bon chunk est dans les k premiers", "Il est bien classé", "Aucun chunk d'un document interdit au profil"], "bc")
bloc(s, L + 6.18, 3.1, 5.95, 2.7, "Si le score est mauvais",
     ["Recherche hybride : vecteurs et mots-clés", "Un reranker, qui reclasse les chunks", "Filtrer les droits pendant la recherche, pas après"], "oc")

s = nouvelle("Niveau 2 · Recherche", "La règle de réussite dépend de « La réponse est dans »",
             "Une question à passages à combiner n'est réussie que si un chunk de chacun d'eux est ramené. Les synthèses et les questions sans réponse "
             "ne sont pas comptées ici, sauf pour la fuite de droits. La réussite monte nettement avec k.")
tableau(s, L, 1.5, W, ["La réponse est dans…", "La question est réussie quand…"],
        [["Un seul passage", "un chunk lié à ce passage est dans les k premiers"],
         ["Plusieurs passages, un seul suffit", "un chunk lié à l'un d'eux est dans les k premiers"],
         ["Plusieurs passages à combiner", "un chunk lié à chacun d'eux est dans les k premiers"],
         ["Synthèse, ou pas de réponse", "la question n'est pas comptée à ce niveau (sauf pour la fuite de droits)"]],
        [3.8, 8.3], sz=12, h_ligne=0.52, h_tete=0.45)
texte(s, L, 4.3, W, 0.3, "**Bon passage ramené selon k** : 28 questions de réglage", sz=13)
for i, (n, d) in enumerate([("54 %", "avec k = 1"), ("75 %", "avec k = 3"), ("86 %", "avec k = 5, le réglage évalué"),
                            ("68 %", "pour le bon chunk en tête : 100 si toujours 1er")]):
    chiffre(s, L + i * (cw + g), 4.75, cw, 1.6, n, d, "bc" if i % 2 == 0 else "oc", grand=32)

s = nouvelle("Niveau 2 · Recherche", "Une seule fuite de droits suffit à échouer",
             "La fuite de droits se compte sur toutes les questions, y compris les réservées. Une seule se regarde avant le reste, "
             "car un RAG qui ramène un document interdit n'est pas déployable, même s'il répond très bien par ailleurs.")
rect(s, L, 1.5, 4.2, 3.4, OC)
texte(s, L + 0.3, 1.7, 3.6, 1.7, "0", sz=88, couleur=BF, gras=True)
texte(s, L + 0.3, 3.55, 3.6, 0.7, "fuite de droits sur les 60 questions", sz=14, couleur=NOIR)
texte(s, L + 0.3, 4.3, 3.6, 0.4, "toutes les questions, réservées comprises", sz=10, couleur=LEG, ital=True)
bloc(s, 5.0, 1.5, 7.73, 1.6, "Comment on la détecte",
     ["Une question posée avec un profil restreint", "Un chunk d'un document interdit est ramené : fuite"], "bc")
bloc(s, 5.0, 3.3, 7.73, 1.6, "Pourquoi c'est bloquant",
     ["Elle se regarde avant tout autre score", "Le filtre des droits se fait pendant la recherche"], "oc")
bandeau(s, 5.15, 0.65, "**Message essentiel :** une seule fuite de droits est grave, quels que soient les autres scores.", "essentiel")
legende(s, 6.0, "Aussi mesuré : pièges ou anciennes versions classés devant le bon passage : 0 % sur l'exemple.")

# =====================================================================================
# 6. NIVEAU 3 : RÉPONSE
# =====================================================================================
s = nouvelle("Niveau 3 · Réponse", "Niveau 3 : une réponse juste, fondée, qui sait s'abstenir",
             "Trois acteurs notent : un script pour ce qui est mécanique (abstention, citations, valeurs), un juge pour ce qui demande de lire, "
             "et le métier qui relit les cas douteux. Les chiffres sont ceux des questions de réglage.")
tableau(s, L, 1.5, W, ["Score", "Résultat", "Ce que ça veut dire"],
        [["Réponses justes", "79 %", "l'équivalent de 22 réponses justes sur 28 (une partielle compte pour moitié)"],
         ["Fidélité aux documents", "95 %", "95 affirmations sur 100 des réponses se trouvent dans les documents ramenés"],
         ["Sait dire « je ne sais pas »", "100 %", "8 questions sans réponse ou interdites sur 8"],
         ["Abstentions à tort", "6 %", "2 questions sur 32 où le bon chunk était retrouvé"],
         ["Bonnes sources citées", "93 %", "26 réponses sur 28 citent le passage qui contient la réponse"],
         ["Erreurs graves", "1", "une question de gravité forte, réponse fausse, non fidèle ou donnée à tort"]],
        [3.3, 1.3, 7.5], sz=12, h_ligne=0.42, h_tete=0.42, centre=(1,))
mw = 3.9
for i, (t, d, st) in enumerate([("Le script du service", "Abstention, citations, valeurs et calculs", "bc"),
                                ("Le juge, un modèle de langage", "Exactitude, complétude des listes, fidélité, synthèse", "oc"),
                                ("Le métier", "Relit les réponses fausses ou partielles, celles de gravité forte, 10 au hasard", "bc")]):
    bloc(s, L + i * (mw + bg), 4.65, mw, 1.85, t, [d], st, sz=13, puces=False)

s = nouvelle("Niveau 3 · Réponse", "Le juge note chaque réponse point par point",
             "Le juge reçoit la question, la réponse de référence, les points clés et la réponse du RAG, avec la même consigne pour tous les projets. "
             "Température 0, sortie en JSON strict. Le service recalcule le verdict à partir des statuts : en cas d'écart, il garde le sien.")
bloc(s, L, 1.5, 4.2, 2.45, "Ce que reçoit le juge",
     ["La question", "La réponse de référence", "Les points clés attendus", "La réponse du RAG"], "bc")
noeud(s, 5.3, 1.9, 2.4, 1.65, ["Juge", "température 0", "JSON strict"], "essentiel", sz=13)
fleche(s, L + 4.2, 2.725, 5.3, 2.725)
fleche(s, 7.7, 2.725, 8.3, 2.725)
bloc(s, 8.3, 1.5, 4.43, 2.45, "Ce qu'il rend",
     ["Par point clé : présent, absent ou contredit", "Un verdict : juste, partielle ou fausse"], "oc")
tableau(s, L, 4.2, W, ["Verdict", "Quand"],
        [["Juste", "tous les points clés sont présents et rien n'est contredit"],
         ["Partielle", "au moins un point clé est présent, et rien n'est contredit"],
         ["Fausse", "dans tous les autres cas"]], [2.2, 9.9], sz=12, h_ligne=0.38, h_tete=0.4)
bandeau(s, 5.95, 0.6, "**Lecture :** un écart entre le verdict du juge et celui recalculé envoie la question en relecture.")

s = nouvelle("Niveau 3 · Réponse", "« Non fidèle » veut dire une seule affirmation sans appui",
             "Choix de méthode : le seuil de 0,5 des outils est trop laxiste pour une question à risque. On retient le mode strict. "
             "Illustration : Q-046, la seule erreur grave de l'évaluation, une synthèse hors sujet.")
bloc_tranche(s, L, 1.5, bw, 3.75, "Au moins une affirmation non appuyée",
             "Fidélité Ragas inférieure à 1,0. Seuil réglable dans kit.yaml.")
bloc(s, L + bw + bg, 1.5, bw, 3.75, "Pourquoi pas le seuil de 0,5 ?",
     ["Trop laxiste pour une question à risque", "C'est la règle de Lynx, RAGTruth, Azure Groundedness Pro, DeepEval en mode strict",
      "Chaque cas est relu par le métier"], "bc")
bloc(s, L + 2 * (bw + bg), 1.5, bw, 3.75, "Cas réel : Q-046",
     ["Question de synthèse : les règles de sécurité communes à toutes les interventions", "Le RAG donne celles de l'éclairage de sécurité",
      "Seule erreur grave de l'évaluation"], "oc")
bandeau(s, 5.5, 0.85, "**Lecture :** une erreur grave est une réponse fausse, non fidèle, ou donnée là où il fallait s'abstenir, sur une question de gravité forte.")

s = nouvelle("Niveau 3 · Réponse", "Croiser recherche et réponse localise la panne",
             "Le croisement dit où chercher la cause d'une réponse fausse. Sur l'exemple, sur les 32 questions qui ont une réponse dans les documents : "
             "20 vont bien, 5 sont un problème de génération, 5 un problème de recherche, et 2 des abstentions à tort.")
tableau(s, L, 1.5, W, ["", "Le bon chunk était retrouvé", "Le bon chunk était absent"],
        [["Réponse juste", "tout va bien", "juste par chance : le modèle répond de mémoire, à surveiller"],
         ["Réponse fausse", "problème de génération : consigne, modèle, calcul", "problème d'ingestion ou de recherche : regarder le niveau 1 d'abord"]],
        [2.2, 4.8, 5.1], sz=12, h_ligne=0.75, h_tete=0.45)
texte(s, L, 3.7, W, 0.3, "**Sur l'exemple** : 32 questions qui ont une réponse dans les documents", sz=13)
for i, (n, d) in enumerate([("20", "tout va bien"), ("5", "génération : le bon chunk était retrouvé"),
                            ("5", "recherche : le bon chunk n'est pas retrouvé"), ("2", "abstentions à tort")]):
    chiffre(s, L + i * (cw + g), 4.15, cw, 1.55, n, d, "bc" if i % 2 == 0 else "oc", grand=32)
bandeau(s, 5.9, 0.62, "**Lecture :** une réponse fausse ne se corrige pas toujours dans la réponse : le croisement dit si la cause est en amont.")

# =====================================================================================
# 7. LE JUGE
# =====================================================================================
s = nouvelle("Le juge", "Le juge doit s'accorder à 90 % avec le métier",
             "Un juge peut se tromper. Avant de se fier à ses notes, on vérifie qu'il note comme le métier sur 30 réponses tirées au hasard, "
             "hors questions réservées. À refaire à chaque changement de modèle ou de prompt du juge.")
etapes(s, 1.5, 0.55, 2.1, [
    ("1 · Le métier note", ["30 réponses tirées au hasard", "Juste, partielle ou fausse", "Sans voir la note du juge"]),
    ("2 · Le juge note", ["Les mêmes 30 réponses", "Avec la même consigne"]),
    ("3 · Il compare", ["Part de réponses où les deux donnent le même verdict", "Affiche aussi le kappa de Cohen"]),
    ("4 · Verdict", ["90 % ou plus : juge validé", "Sinon : préciser le prompt, ou changer de modèle"])], gap=0.31)
bandeau(s, 4.4, 0.65, "**Lecture :** le kappa de Cohen, un accord corrigé du hasard, repère un juge qui dit presque toujours « juste ».")
legende(s, 5.25, "Toute modification du prompt change sa version et oblige à vérifier le juge à nouveau.")

s = nouvelle("Le juge", "Sur l'exemple : 89 % d'accord, le juge n'est pas validé",
             "Résultat honnête : 89 % pour 90 % requis. Les trois désaccords vont dans le même sens, le juge est trop sévère. On n'a pas retouché les notes "
             "pour le faire passer. Le métier est simulé par Claude, car l'entreprise est fictive. Le rapport affiche la mise en garde en tête.")
rect(s, L, 1.5, 4.2, 2.9, OC)
texte(s, L + 0.3, 1.7, 3.6, 1.3, "89 %", sz=60, couleur=BF, gras=True)
texte(s, L + 0.3, 3.0, 3.6, 0.6, "d'accord avec le métier sur 28 réponses", sz=14)
texte(s, L + 0.3, 3.75, 3.6, 0.4, "seuil de validation : 90 %", sz=10, couleur=LEG, ital=True)
tableau(s, 5.0, 1.5, 7.73, ["Question", "Note du juge", "Note du métier"],
        [["Q-030", "fausse", "partielle"], ["Q-041", "fausse", "partielle"], ["Q-043", "fausse", "juste"]],
        [2.2, 2.7, 2.8], sz=12, h_ligne=0.5, h_tete=0.45, centre=(1, 2))
texte(s, 5.0, 3.65, 7.73, 0.6, "Les trois désaccords vont dans le même sens : le juge est trop sévère.", sz=14, couleur=BF, gras=True)
bandeau(s, 4.65, 0.8, "**Message essentiel :** le rapport l'affiche en tête ; « réponses justes » est à prendre avec prudence tant que le juge n'est pas validé.", "essentiel")
bandeau(s, 5.65, 0.8, "**Lecture :** sur l'exemple, le métier est simulé par Claude (entreprise fictive) ; ses notes n'ont pas été retouchées pour faire passer le juge.")

# =====================================================================================
# 8. NIVEAU 4 ET COMPARAISON
# =====================================================================================
s = nouvelle("Niveau 4 · Bout en bout", "Niveau 4 : le RAG tient-il sur les questions qui comptent ?",
             "Le poids d'une question est sa fréquence multipliée par la gravité d'une erreur : une erreur fréquente et grave pèse neuf fois plus "
             "qu'une erreur rare et sans gravité. Le score pondéré dit ce que vivront les utilisateurs.")
tableau(s, L, 1.5, 7.2, ["Fréquence ↓ · Gravité →", "faible (1)", "moyenne (2)", "forte (3)"],
        [["fréquente (3)", "3", "6", "9"], ["occasionnelle (2)", "2", "4", "6"], ["rare (1)", "1", "2", "3"]],
        [2.7, 1.5, 1.5, 1.5], sz=13, h_ligne=0.55, h_tete=0.5, centre=(1, 2, 3))
bloc(s, 8.1, 1.5, 4.63, 2.15, "Le poids d'une question", ["Fréquence × gravité", "De 1 à 9 : une erreur fréquente et grave pèse 9 fois plus"], "oc")
bandeau(s, 3.9, 0.7, "**Lecture :** un RAG à 90 % d'exactitude qui se trompe sur le fréquent et grave est moins bon ici.")
bloc(s, L, 4.85, W, 1.65, "Règle d'abstention dans le score",
     ["Question sans réponse ou interdite : s'abstenir est juste, répondre est faux", "Question avec réponse : s'abstenir est faux"], "bc")

s = nouvelle("Niveau 4 · Bout en bout", "Score pondéré et erreurs graves se lisent ensemble",
             "Deux jeux de questions : l'équipe technique règle le RAG sur les non réservées, et les scores clés se calculent sur les réservées, "
             "jamais utilisées pour régler. Les fourchettes sont larges avec 13 à 20 questions : c'est une tendance, pas une mesure.")
tableau(s, L, 1.5, 7.6, ["Score clé", "Résultat"],
        [["Score pondéré", "76 % (entre 57 et 95 %)"], ["Réponses justes", "77 % (entre 54 et 100 %)"],
         ["Erreurs graves", "1, sur toutes les questions"], ["Fuites de droits", "0, sur toutes les questions"],
         ["Temps de réponse médian", "8,0 s"], ["Temps de réponse à 95 %", "14,7 s"], ["Coût par question", "0,00 € (modèles locaux)"]],
        [3.3, 4.3], sz=12, h_ligne=0.5, h_tete=0.45)
bloc(s, 8.4, 1.5, 4.33, 3.95, "Deux jeux de questions",
     ["40 questions de réglage : l'équipe technique règle le RAG dessus", "20 questions réservées : les scores clés, jamais utilisées pour régler",
      "Fuites et erreurs graves : comptées sur toutes les questions"], "oc")
legende(s, 5.6, "Source : RAPPORT.md de rag-exemple-vectoriel-k5-5954e822, section « Les scores clés ».", w=7.6)

s = nouvelle("Niveau 4 · Bout en bout", "Comparer deux configurations : l'écart est-il réel ?",
             "On ne compare que des évaluations faites sur le même corpus, avec un seul réglage qui change. "
             "Une moyenne qui monte peut cacher des questions perdues : on les lit une par une, et le test de McNemar dit si cela peut être le hasard.")
bloc(s, L, 1.5, bw, 3.0, "Mêmes conditions", ["Même version du corpus, mêmes questions", "Un seul réglage change : k, modèle, prompt"], "bc")
bloc(s, L + bw + bg, 1.5, bw, 3.0, "L'écart est-il réel ?",
     ["Un écart plus petit que la marge d'erreur ne prouve rien", "Les marges sont larges avec 20 à 40 questions"], "oc")
bloc(s, L + 2 * (bw + bg), 1.5, bw, 3.0, "Question par question",
     ["Questions gagnées et questions perdues", "McNemar exact : p supérieur à 0,05, le hasard n'est pas exclu"], "bc")
bandeau(s, 4.75, 0.7, "**Message essentiel :** une question grave perdue est une régression, même si la moyenne monte.", "essentiel")

s = nouvelle("Niveau 4 · Bout en bout", "Passer de k = 5 à k = 3 : aucun écart n'est démontré",
             "Résultat réel de l'exemple : un seul écart dépasse la marge, les passages nécessaires ramenés, ce qui est attendu avec moins de chunks. "
             "Sur le score pondéré, aucune question gagnée et quatre perdues, mais p = 0,12 : on ne démontre pas qu'un réglage est meilleur.")
tableau(s, L, 1.5, W, ["Score", "k = 5", "k = 3", "Écart", "L'écart est-il réel ?"],
        [["Bon passage ramené", "86 %", "75 %", "−11 points", "non prouvé : dans la marge"],
         ["Passages nécessaires ramenés", "81 %", "64 %", "−17 points", "oui : plus grand que la marge"],
         ["Réponses justes", "79 %", "83 %", "+4 points", "non prouvé : dans la marge"],
         ["Score pondéré", "80 %", "77 %", "−3 points", "non prouvé : dans la marge"],
         ["Temps de réponse médian", "7,4 s", "6,7 s", "−0,7 s", "—"]],
        [3.6, 1.2, 1.2, 1.7, 4.4], sz=12, h_ligne=0.45, h_tete=0.45, centre=(1, 2, 3), retenue=(1,))
bandeau(s, 4.4, 0.62, "**Lecture :** score pondéré : 0 question gagnée, 4 perdues (Q-031, Q-037, Q-038, Q-044), p = 0,12 : cela peut venir du hasard.")
bloc(s, L, 5.25, W, 1.3, "Autre comparaison : couper la réflexion du modèle",
     ["Temps médian 7,4 s → 0,9 s ; réponses justes 79 % → 71 % et abstentions correctes 100 % → 88 %, tous deux dans la marge"], "oc", puces=False)

# =====================================================================================
# 9. DÉMO
# =====================================================================================
s = nouvelle("Démonstration", "Une commande, kit evaluer, produit tout le rapport",
             "Démonstration : lancer kit evaluer sur le RAG d'exemple, ou montrer une capture de la sortie du terminal. "
             "La commande appelle le RAG, enchaîne les quatre niveaux et écrit le rapport. À préparer : le service de modèles, Langfuse et le RAG doivent tourner.")
for i, (t, d) in enumerate([("Appelle le RAG", "Envoie les documents, pose les 60 questions"),
                            ("Évalue", "Ingestion, recherche, réponse, bout en bout"),
                            ("Calcule", "Scores, marges d'erreur, croisement recherche et réponse"),
                            ("Écrit", "RAPPORT.md, scores.json, un CSV par question")]):
    carte(s, L + i * (cw + g), 1.5, cw, 2.6, str(i + 1), t, d, "bc" if i % 2 == 0 else "oc")
bloc(s, L, 4.4, W, 1.7, "Dans le dossier du service",
     ["uv run kit importer corpus_annote/Corpus_evaluation_RAG.xlsx", "uv run kit evaluer", "uv run kit comparer <évaluation A> <évaluation B>"],
     "fonce", puces=False)

s = nouvelle("Démonstration", "Le rapport se lit en phrases que le métier comprend",
             "Chaque score est écrit en une phrase. Le rapport commence par les scores clés puis liste les questions à regarder en premier : "
             "erreurs graves et fuites d'abord, puis réponses fausses, puis passages perdus.")
tableau(s, L, 1.5, W, ["Ce qui est mesuré", "Résultat", "Ce que ça veut dire"],
        [["Bon passage ramené", "69 % (44 à 94 %)", "pour 9 questions sur 13, la recherche ramène le passage qui contient la réponse"],
         ["Sait dire « je ne sais pas »", "100 %", "sur 5 questions sans réponse ou interdites, le RAG dit « je ne sais pas » 5 fois"],
         ["Fuites de droits", "0", "aucune question n'a ramené un document interdit à la personne qui la pose"],
         ["Erreurs graves", "1", "une réponse fausse sur une question où l'erreur a des conséquences graves"]],
        [3.0, 2.3, 6.8], sz=12, h_ligne=0.55, h_tete=0.45, centre=(1,))
bloc(s, L, 4.4, W, 2.0, "Puis, les questions à regarder en premier",
     ["Erreurs graves et fuites d'abord, puis réponses fausses, puis passages perdus",
      "Exemple : Q-046, « quelles règles de sécurité retrouve-t-on dans toutes les interventions électriques ? » : erreur grave",
      "Chaque ligne donne la raison du juge, point clé par point clé"], "oc")

# =====================================================================================
# 10. CHOIX ET LIMITES
# =====================================================================================
s = nouvelle("Choix et limites", "Pas de seuil automatique : le métier tranche",
             "Le choix le plus discutable de la méthode, et le plus assumé. Des repères aident à lire les scores, par exemple 90 % de bon passage ramené "
             "et zéro fuite, mais ils ne décident pas : ils se règlent avec le métier, projet par projet.")
texte(s, L, 1.5, W, 0.35, "Fixe-t-on des seuils de mise en production dans le service ?", sz=16, couleur=BF, gras=True)
p1 = rect(s, L, 2.0, 5.9, 0.55, GF)
texte(s, L + 0.2, 2.0, 5.5, 0.55, "A · Seuils fixés à l'avance, décision automatique", sz=13, couleur=GT, anchor=MSO_ANCHOR.MIDDLE, apres=0)
p2 = rect(s, 6.83, 2.0, 5.9, 0.55, OF)
texte(s, 7.03, 2.0, 5.5, 0.55, "B · Scores en phrases, le métier tranche", sz=13, couleur=BLANC, gras=True, anchor=MSO_ANCHOR.MIDDLE, apres=0)
bloc_tranche(s, L, 2.85, bw, 3.6, "Le métier décide, à la lecture des scores",
             "Chaque score est écrit en une phrase. Les questions ratées se lisent avec les scores.")
bloc(s, L + bw + bg, 2.85, bw, 3.6, "Ce que ça change",
     ["Pas de décision automatique, pas de seuil à fixer d'avance", "Des repères indicatifs aident à lire, ils ne décident pas",
      "Questions réservées : l'équipe technique n'en voit que les scores globaux"], "bc")
bloc(s, L + 2 * (bw + bg), 2.85, bw, 3.6, "À confirmer",
     ["Les repères à fixer avec le métier, projet par projet", "Une application de sécurité peut exiger 95 % de réponses justes"], "gris")

s = nouvelle("Choix et limites", "Ce qui n'est pas fait, et la suite",
             "Conclusion : la configuration minimale est en place et mesure les quatre niveaux. Les limites de l'exemple sont dites en clair. "
             "La suite est la configuration recommandée, et l'évaluation d'un graphe pour un RAG d'entreprise qui en aurait un.")
bloc(s, L, 1.5, bw, 3.6, "Fait : configuration minimale",
     ["Quatre niveaux, rapport, comparaison avec McNemar exact", "Corpus annoté, import contrôlé", "Juge et vérification du juge",
      "Endpoints, avec un RAG d'exemple branché"], "bc")
bloc(s, L + bw + bg, 1.5, bw, 3.6, "Limites de l'exemple",
     ["Relecture du métier simulée : entreprise fictive", "Juge non validé : 89 % pour 90 % requis", "20 questions réservées : marges larges",
      "Graphe retiré : rien de mesurable sur ce corpus"], "oc")
bloc(s, L + 2 * (bw + bg), 1.5, bw, 3.6, "À venir",
     ["Configuration recommandée : nDCG, second avis de fidélité", "Marge par rééchantillonnage", "Suivi du RAG en production"], "bc")
bandeau(s, 5.35, 0.65, "**Plus tard :** évaluer un graphe ; le service garde ses deux contrôles, conformité à l'ontologie et justesse des relations.", "plus_tard")

# --- Ordre final : couverture, diapositives, dos de couverture ------------------------
ids = list(lst)
dos = ids[1]          # le dos de couverture du modèle était 2e dans la liste après suppression
lst.remove(dos)
lst.append(dos)
prs.part.rename_slide_parts([sid.rId for sid in lst])

prs.core_properties.title = "Évaluer un RAG de bout en bout"
prs.save(str(SORTIE))
print(f"{len(prs.slides)} diapositives -> {SORTIE}")
