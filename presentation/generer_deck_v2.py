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
SORTIE = Path(__file__).with_name("Evaluer_un_RAG_de_bout_en_bout_V2.pptx")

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
remplacer(textes[1], "Méthode, service et résultats sur un RAG d'exemple", 26)
auteur = copy.deepcopy(textes[1].text_frame.paragraphs[0]._p)
textes[1].text_frame._txBody.append(auteur)
runs_a = auteur.findall(qn("a:r"))[0]
runs_a.find(qn("a:t")).text = "Florian Horellou · décembre 2026"
runs_a.find(qn("a:rPr")).set("sz", "1800")
poser_notes(couv,
    "Présentation d'environ 25 à 30 minutes : un service qui évalue n'importe quel RAG sur quatre niveaux, "
    "et ses résultats sur un RAG d'exemple. Public averti : on ne réexplique pas le RAG, on entre dans la méthode.")

# =====================================================================================
# V2 : 19 diapositives de contenu, directes, texte un cran plus gros
# =====================================================================================
cw, g = 2.85, (W - 4 * 2.85) / 3
bw = 3.9
bg = (W - 3 * bw) / 2

# 1. CADRAGE ---------------------------------------------------------------------------
s = nouvelle("Cadrage", "Un RAG se valide niveau par niveau, pas à l'impression",
             "Une réponse fausse peut venir de n'importe quel niveau : on les évalue dans l'ordre pour localiser la panne, pas seulement pour noter. "
             "Les chiffres du bas sont ceux du jeu d'essai utilisé tout au long de la présentation.")
for i, (t, d) in enumerate([("Ingestion", "Rien ne s'est perdu en lisant et en découpant les documents."),
                            ("Recherche", "Le bon passage est ramené, jamais un document interdit."),
                            ("Réponse", "Juste, fidèle aux documents, et sait dire « je ne sais pas »."),
                            ("Bout en bout", "Bon sur les questions qui comptent, rapide, pas cher.")]):
    carte(s, L + i * (cw + g), 1.5, cw, 2.55, str(i + 1), t, d, "bc" if i % 2 == 0 else "oc")
texte(s, L, 4.4, W, 0.35, "**Le jeu d'essai :** un RAG vectoriel simple, sur un corpus fictif de maintenance électrique", sz=14)
for i, (n, d) in enumerate([("50", "documents : procédures, comptes rendus, notes"), ("60", "questions, dont 20 réservées à la décision"),
                            ("97", "passages annotés, copiés-collés"), ("20", "pages scannées retapées, pour l'OCR")]):
    chiffre(s, L + i * (cw + g), 4.9, cw, 1.6, n, d, "bc" if i % 2 == 0 else "oc", grand=32)

# 2. ARCHITECTURE ------------------------------------------------------------------------
s = nouvelle("Architecture", "Deux services indépendants, reliés par quatre endpoints",
             "Le service d'évaluation ne connaît pas le code du RAG, et inversement. Ils se parlent par quatre adresses web de forme fixe. "
             "Point de méthode : le service envoie lui-même ses documents, donc il sait exactement ce que le RAG a reçu, et le RAG ne voit jamais les annotations.")
conteneur(s, L, 1.5, 4.7, 2.55, "Service d'évaluation")
noeud(s, L + 0.2, 1.95, 1.7, 0.75, "Corpus annoté", "oc")
noeud(s, L + 0.2, 3.05, 1.7, 0.75, "RAPPORT.md", "oc")
noeud(s, 3.1, 1.95, 1.9, 1.85, ["Les quatre", "évaluations"], "essentiel", sz=15)
fleche(s, L + 1.9, 2.325, 3.1, 2.325)
fleche(s, 3.1, 3.425, L + 1.9, 3.425)
conteneur(s, 8.7, 1.5, 4.03, 2.55, "Votre RAG")
noeud(s, 8.95, 1.95, 3.53, 1.85, ["Quatre endpoints", "① ingérer · ② montrer l'index", "③ rechercher · ④ répondre"], "bc", sz=13)
fleche(s, 5.0, 2.55, 8.95, 2.55)
fleche(s, 8.95, 3.55, 5.0, 3.55)
texte(s, 5.4, 2.12, 3.4, 0.35, "① documents · ③ ④ questions", sz=12, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
texte(s, 5.4, 3.12, 3.4, 0.35, "② index · ③ ④ réponses", sz=12, couleur=BF, gras=True, align=PP_ALIGN.CENTER)
bloc(s, L, 4.25, 6.9, 2.3, "Les quatre endpoints",
     ["**① ingérer :** le service envoie les documents", "**② montrer l'index :** version, chunks, pages lues",
      "**③ rechercher :** chunks retrouvés pour une question", "**④ répondre :** réponse, sources, abstention"], "bc")
bloc(s, 7.7, 4.25, 5.03, 2.3, "Ce que ça garantit",
     ["Le service envoie lui-même les documents", "Le RAG ne voit jamais les annotations", "Il les range à part de sa production"], "oc")

# 3. CORPUS ANNOTÉ ------------------------------------------------------------------------
s = nouvelle("Corpus annoté", "Le métier annote : question, réponse, passage exact",
             "Le métier remplit un fichier Excel, feuille par feuille. L'essentiel : pour chaque question, la bonne réponse en une à trois phrases, les points clés attendus, "
             "et le passage exact où elle se trouve, copié-collé du document. À l'import, une ligne fausse bloque tout : un corpus à moitié importé fausserait l'évaluation sans que personne le voie.")
tableau(s, L, 1.5, W, ["Feuille", "Une ligne par…", "Ce que le métier écrit"],
        [["Documents", "document", "référence, type, version, format, droits d'accès, en vigueur ou non"],
         ["Questions", "question", "type de réponse, « la réponse est dans », réponse attendue, points clés, fréquence, gravité"],
         ["Passages", "endroit de la réponse", "document, page, type d'élément, passage copié-collé, « répond »"],
         ["Pages OCR", "page scannée retapée", "le texte exact de la page, pour mesurer l'OCR"]],
        [1.7, 2.8, 7.6], sz=13, h_ligne=0.78, h_tete=0.45)
bandeau(s, 5.3, 0.8, "**Message essentiel :** à l'import, une ligne fausse bloque tout : rien n'est importé tant qu'il en reste une.", "essentiel")

# 4. RATTACHEMENT -----------------------------------------------------------------------------
s = nouvelle("Corpus annoté", "Chaque passage est copié-collé puis rattaché à un chunk",
             "Le rattachement relie chaque passage du métier à un chunk du RAG : même référence de document, même page, puis comparaison des textes après normalisation. "
             "La règle change selon le type d'élément : un texte scanné tolère les fautes d'OCR, un tableau compare des ensembles de mots.")
noeud(s, L, 1.5, 3.6, 1.0, ["Passage du métier", "document, page, texte"], "oc")
noeud(s, 4.7, 1.5, 3.6, 1.0, ["Chunk du RAG", "même référence, même page"], "bc")
noeud(s, 8.8, 1.5, 3.93, 1.0, ["Textes comparés", "après normalisation"], "essentiel")
fleche(s, L + 3.6, 2.0, 4.7, 2.0)
fleche(s, 8.3, 2.0, 8.8, 2.0)
tableau(s, L, 2.8, W, ["Type d'élément", "Le passage est rattaché quand…", "Dans l'exemple"],
        [["Texte ou fiche de GED", "le chunk contient le passage, ou lui ressemble à 95 %", "55 passages"],
         ["Tableau", "mêmes mots que le passage, dans n'importe quel ordre, à 90 %", "27 passages"],
         ["Texte scanné", "une partie du chunk ressemble au passage à 90 % : l'OCR fait des fautes", "10 passages"],
         ["Image ou schéma", "un chunk de type « image ou schéma » existe à cette page", "5 passages"]],
        [2.5, 7.4, 2.2], sz=13, h_ligne=0.6, h_tete=0.45, centre=(2,))
bandeau(s, 5.8, 0.65, "**Lecture :** un passage sur deux chunks voisins est rattaché, mais compté comme coupé.")

# 5. CAS QUI PIÈGENT ----------------------------------------------------------------------------
s = nouvelle("Corpus annoté", "Droits, versions, fiches de GED : les cas qui piègent",
             "Le corpus est construit pour contenir les cas où un RAG se trompe : document interdit, ancienne version, fiche de base documentaire, question sans réponse. "
             "Chacun est annoté, donc chacun est mesuré séparément. 6 passages sont annotés « piège » : le RAG ne doit pas les citer.")
for i, (t, d) in enumerate([("Droits", "4 documents réservés au profil « Maintenance » : en ramener un à un autre profil est une fuite."),
                            ("Versions", "1 document remplacé par une version plus récente : citer l'ancienne est un piège."),
                            ("Fiches de GED", "17 fiches : la « page » est le nom du champ ; un chunk par fiche est accepté."),
                            ("Sans réponse", "10 questions sans réponse, 3 non accessibles à leur profil : le RAG doit s'abstenir.")]):
    carte(s, L + i * (cw + g), 1.5, cw, 3.1, str(i + 1), t, d, "bc" if i % 2 == 0 else "oc")
bandeau(s, 4.85, 0.8, "**Message essentiel :** chaque cas est annoté dans le corpus : ses erreurs ne se noient pas dans une moyenne.", "essentiel")

# 6. NIVEAU 1 -----------------------------------------------------------------------------------
s = nouvelle("Niveau 1 · Ingestion", "Tous les passages sont rattachés ; l'OCR reste à 15 %",
             "Au niveau 1, on ne pose aucune question au RAG : on vérifie ce qu'il a retenu. Un passage perdu ici est perdu pour de bon, aucun réglage de la recherche ne le retrouvera. "
             "Sur l'exemple, tout est présent, bien étiqueté et rattaché ; le point faible est la lecture des scans (repère de la méthode : 2 % au plus).")
tableau(s, L, 1.5, W, ["Score", "Résultat", "Ce que ça veut dire"],
        [["Documents présents dans la base", "100 %", "50 documents sur 50 sont dans la base du RAG"],
         ["Étiquettes complètes", "100 %", "534 chunks sur 534 portent source, page et droits"],
         ["Passages du métier retrouvés", "100 %", "61 passages sur 61 se retrouvent dans un chunk"],
         ["Passages coupés en deux", "0 %", "aucun passage n'est coupé entre deux chunks"],
         ["Erreur de lecture des scans", "15 %", "15 caractères sur 100 sont mal lus sur les pages scannées"]],
        [3.7, 1.4, 7.0], sz=13, h_ligne=0.52, h_tete=0.45, centre=(1,), retenue=(4,))
bandeau(s, 4.8, 1.0, "**Si un passage n'est pas rattaché**, le service le liste avec sa cause probable : page mal notée, OCR trop éloigné, tableau mal extrait. Ici : 0 passage sur 97.")
legende(s, 6.0, "Source : RAPPORT.md de rag-exemple-vectoriel-k5-5954e822, 40 questions de réglage.")

# 7. NIVEAU 2 : RÈGLE -----------------------------------------------------------------------------
s = nouvelle("Niveau 2 · Recherche", "La règle de réussite dépend de « La réponse est dans »",
             "Au niveau 2, pour chaque question on regarde les k chunks ramenés : le bon est-il dedans, bien classé ? Une question à passages à combiner n'est réussie que si un chunk de chacun d'eux est ramené. "
             "Les synthèses et les questions sans réponse ne sont pas comptées ici, sauf pour la fuite de droits. La réussite monte nettement avec k.")
tableau(s, L, 1.5, W, ["La réponse est dans…", "La question est réussie quand…"],
        [["Un seul passage", "un chunk lié à ce passage est dans les k premiers"],
         ["Plusieurs passages, un seul suffit", "un chunk lié à l'un d'eux est dans les k premiers"],
         ["Plusieurs passages à combiner", "un chunk lié à chacun d'eux est dans les k premiers"],
         ["Synthèse, ou pas de réponse", "non comptée à ce niveau (sauf pour la fuite de droits)"]],
        [4.0, 8.1], sz=13, h_ligne=0.52, h_tete=0.45)
texte(s, L, 4.3, W, 0.35, "**Bon passage ramené selon k** : 28 questions de réglage", sz=14)
for i, (n, d) in enumerate([("54 %", "avec k = 1"), ("75 %", "avec k = 3"), ("86 %", "avec k = 5, le réglage évalué"),
                            ("68 %", "bon chunk en tête : 100 si toujours 1er")]):
    chiffre(s, L + i * (cw + g), 4.8, cw, 1.7, n, d, "bc" if i % 2 == 0 else "oc", grand=32)

# 8. NIVEAU 2 : FUITE DE DROITS ----------------------------------------------------------------------
s = nouvelle("Niveau 2 · Recherche", "Une seule fuite de droits suffit à échouer",
             "La fuite de droits se compte sur toutes les questions, y compris les réservées. Une seule se regarde avant le reste : "
             "un RAG qui ramène un document interdit n'est pas déployable, même s'il répond très bien par ailleurs. Aussi mesuré : pièges ou anciennes versions devant le bon passage, 0 % ici.")
rect(s, L, 1.5, 4.2, 3.4, OC)
texte(s, L + 0.3, 1.7, 3.6, 1.7, "0", sz=88, couleur=BF, gras=True)
texte(s, L + 0.3, 3.55, 3.6, 0.8, "fuite de droits sur les 60 questions", sz=15, couleur=NOIR)
bloc(s, 5.0, 1.5, 7.73, 1.6, "Comment on la détecte",
     ["Une question posée avec un profil restreint", "Un chunk interdit est ramené : fuite"], "bc")
bloc(s, 5.0, 3.3, 7.73, 1.6, "Pourquoi c'est bloquant",
     ["Elle se regarde avant tout autre score", "Le filtre des droits se fait pendant la recherche"], "oc")
bandeau(s, 5.15, 0.8, "**Message essentiel :** une seule fuite de droits est grave, quels que soient les autres scores.", "essentiel")

# 9. NIVEAU 3 ----------------------------------------------------------------------------------------
s = nouvelle("Niveau 3 · Réponse", "Niveau 3 : une réponse juste, fondée, qui sait s'abstenir",
             "Trois acteurs notent : un script pour ce qui est mécanique (abstention, citations, valeurs), un juge pour ce qui demande de lire, "
             "et le métier qui relit les cas douteux. Les chiffres sont ceux des questions de réglage.")
tableau(s, L, 1.5, W, ["Score", "Résultat", "Ce que ça veut dire"],
        [["Réponses justes", "79 %", "22 réponses justes sur 28 (une partielle compte pour moitié)"],
         ["Fidélité aux documents", "95 %", "95 affirmations sur 100 se trouvent dans les documents ramenés"],
         ["Sait dire « je ne sais pas »", "100 %", "8 questions sans réponse ou interdites sur 8"],
         ["Abstentions à tort", "6 %", "2 questions sur 32 où le bon chunk était retrouvé"],
         ["Bonnes sources citées", "93 %", "26 réponses sur 28 citent le bon passage"],
         ["Erreurs graves", "1", "question grave : réponse fausse, non fidèle ou donnée à tort"]],
        [3.4, 1.3, 7.4], sz=13, h_ligne=0.5, h_tete=0.45, centre=(1,))
bandeau(s, 5.2, 1.0, "**Qui note quoi :** le script note l'abstention, les citations et les valeurs ; le juge note l'exactitude, les listes, la fidélité et la synthèse ; le métier relit les cas douteux.")

# 10. LE JUGE -----------------------------------------------------------------------------------------
s = nouvelle("Niveau 3 · Réponse", "Le juge note chaque réponse point par point",
             "Le juge reçoit la question, la réponse de référence, les points clés et la réponse du RAG, avec la même consigne pour tous les projets. "
             "Température 0, sortie en JSON strict. Le service recalcule le verdict à partir des statuts : en cas d'écart, il garde le sien et envoie la question en relecture.")
bloc(s, L, 1.5, 4.2, 2.2, "Ce que reçoit le juge",
     ["La question", "La réponse de référence", "Les points clés attendus", "La réponse du RAG"], "bc")
noeud(s, 5.3, 1.8, 2.4, 1.6, ["Juge", "température 0", "JSON strict"], "essentiel", sz=14)
fleche(s, L + 4.2, 2.6, 5.3, 2.6)
fleche(s, 7.7, 2.6, 8.3, 2.6)
bloc(s, 8.3, 1.5, 4.43, 2.2, "Ce qu'il rend",
     ["Par point clé : présent, absent ou contredit", "Un verdict : juste, partielle ou fausse"], "oc")
tableau(s, L, 3.95, W, ["Verdict", "Quand"],
        [["Juste", "tous les points clés sont présents et rien n'est contredit"],
         ["Partielle", "au moins un point clé est présent, et rien n'est contredit"],
         ["Fausse", "dans tous les autres cas"]], [2.2, 9.9], sz=13, h_ligne=0.42, h_tete=0.42)
bandeau(s, 5.85, 0.65, "**Lecture :** si le verdict du juge diffère de celui recalculé, la question part en relecture.")

# 11. NON FIDÈLE -------------------------------------------------------------------------------------
s = nouvelle("Niveau 3 · Réponse", "« Non fidèle » veut dire une seule affirmation sans appui",
             "Choix de méthode : le seuil de 0,5 des outils est trop laxiste pour une question à risque. On retient le mode strict. "
             "Illustration : Q-046, la seule erreur grave de l'évaluation, une synthèse hors sujet.")
bloc_tranche(s, L, 1.5, bw, 3.6, "Au moins une affirmation non appuyée",
             "Fidélité Ragas inférieure à 1,0 ; seuil réglable.")
bloc(s, L + bw + bg, 1.5, bw, 3.6, "Pourquoi pas 0,5 ?",
     ["Trop laxiste pour une question à risque", "Règle de Lynx, RAGTruth, Azure Groundedness Pro, DeepEval", "Chaque cas est relu par le métier"], "bc")
bloc(s, L + 2 * (bw + bg), 1.5, bw, 3.6, "Cas réel : Q-046",
     ["Synthèse : les règles de sécurité communes à toutes les interventions", "Le RAG donne celles de l'éclairage de sécurité", "Seule erreur grave"], "oc")
bandeau(s, 5.3, 0.95, "**Lecture :** erreur grave = réponse fausse, non fidèle, ou donnée là où il fallait s'abstenir, sur une question de gravité forte.")

# 12. CROISEMENT -----------------------------------------------------------------------------------
s = nouvelle("Niveau 3 · Réponse", "Croiser recherche et réponse localise la panne",
             "Le croisement dit où chercher la cause d'une réponse fausse. Sur l'exemple, sur les 32 questions qui ont une réponse dans les documents : "
             "20 vont bien, 5 sont un problème de génération, 5 un problème de recherche, et 2 des abstentions à tort.")
tableau(s, L, 1.5, W, ["", "Le bon chunk était retrouvé", "Le bon chunk était absent"],
        [["Réponse juste", "tout va bien", "juste par chance : à surveiller"],
         ["Réponse fausse", "problème de génération : consigne, modèle", "problème d'ingestion ou de recherche : niveau 1 d'abord"]],
        [2.2, 4.8, 5.1], sz=13, h_ligne=0.8, h_tete=0.45)
texte(s, L, 3.75, W, 0.35, "**Sur l'exemple** : 32 questions avec réponse dans les documents", sz=14)
for i, (n, d) in enumerate([("20", "tout va bien"), ("5", "génération : le bon chunk était retrouvé"),
                            ("5", "recherche : le bon chunk n'est pas retrouvé"), ("2", "abstentions à tort")]):
    chiffre(s, L + i * (cw + g), 4.2, cw, 1.6, n, d, "bc" if i % 2 == 0 else "oc", grand=32)
bandeau(s, 5.95, 0.6, "**Lecture :** une réponse fausse ne vient pas toujours de la génération.")

# 13. LE JUGE : VÉRIFICATION ---------------------------------------------------------------------
s = nouvelle("Le juge", "Le juge s'accorde à 89 % avec le métier : non validé",
             "Un juge peut se tromper : on vérifie qu'il note comme le métier sur 30 réponses tirées au hasard, hors questions réservées, sans que le métier voie la note du juge. "
             "Il faut 90 % d'accord ; le service affiche aussi le kappa de Cohen. Ici 89 % : les trois désaccords vont dans le même sens, le juge est trop sévère. "
             "On n'a pas retouché les notes pour le faire passer. Le métier est simulé par Claude, car l'entreprise est fictive.")
rect(s, L, 1.5, 3.9, 2.5, OC)
texte(s, L + 0.3, 1.65, 3.4, 1.1, "89 %", sz=54, couleur=BF, gras=True)
texte(s, L + 0.3, 2.8, 3.4, 0.9, "d'accord avec le métier sur 28 réponses ; seuil : 90 %", sz=14)
bloc(s, 4.7, 1.5, 8.03, 2.5, "Comment on le vérifie",
     ["Le métier note 30 réponses, sans voir la note du juge", "Le service compare : 90 % d'accord sont requis",
      "Sinon : préciser le prompt, ou changer de modèle"], "bc")
tableau(s, L, 4.2, W, ["Question", "Note du juge", "Note du métier"],
        [["Q-030", "fausse", "partielle"], ["Q-041", "fausse", "partielle"], ["Q-043", "fausse", "juste"]],
        [2.5, 4.8, 4.8], sz=13, h_ligne=0.36, h_tete=0.4, centre=(1, 2))
bandeau(s, 5.85, 0.7, "**Message essentiel :** « réponses justes » est à prendre avec prudence ; le métier est ici simulé par Claude.", "essentiel")

# 14. NIVEAU 4 ----------------------------------------------------------------------------------------
s = nouvelle("Niveau 4 · Bout en bout", "Niveau 4 : le RAG tient-il sur les questions qui comptent ?",
             "Le poids d'une question est sa fréquence multipliée par la gravité d'une erreur : une erreur fréquente et grave pèse neuf fois plus "
             "qu'une erreur rare et sans gravité. Le score pondéré dit ce que vivront les utilisateurs.")
tableau(s, L, 1.5, 7.2, ["Fréquence × gravité", "faible (1)", "moyenne (2)", "forte (3)"],
        [["fréquente (3)", "3", "6", "9"], ["occasionnelle (2)", "2", "4", "6"], ["rare (1)", "1", "2", "3"]],
        [2.5, 1.4, 1.7, 1.4], sz=14, h_ligne=0.55, h_tete=0.5, centre=(1, 2, 3))
bloc(s, 8.1, 1.5, 4.63, 2.15, "Le poids d'une question", ["Fréquence × gravité", "Une erreur fréquente et grave pèse 9 fois plus"], "oc")
bandeau(s, 3.9, 0.8, "**Lecture :** un RAG à 90 % d'exactitude qui se trompe sur le fréquent et grave est moins bon ici.")
bloc(s, L, 4.95, W, 1.55, "Règle d'abstention dans le score",
     ["Question sans réponse ou interdite : s'abstenir est juste, répondre est faux", "Question avec réponse : s'abstenir est faux"], "bc")

# 15. SCORES CLÉS ----------------------------------------------------------------------------------
s = nouvelle("Niveau 4 · Bout en bout", "Score pondéré et erreurs graves se lisent ensemble",
             "Deux jeux de questions : l'équipe technique règle le RAG sur les non réservées, et les scores clés se calculent sur les réservées, jamais utilisées pour régler. "
             "Les fourchettes sont larges avec 13 à 20 questions : c'est une tendance, pas une mesure.")
tableau(s, L, 1.5, 7.6, ["Score clé", "Résultat"],
        [["Score pondéré", "76 % (entre 57 et 95 %)"], ["Réponses justes", "77 % (entre 54 et 100 %)"],
         ["Erreurs graves", "1, sur toutes les questions"], ["Fuites de droits", "0, sur toutes les questions"],
         ["Temps de réponse médian", "8,0 s"], ["Temps de réponse à 95 %", "14,7 s"], ["Coût par question", "0,00 € (modèles locaux)"]],
        [3.3, 4.3], sz=13, h_ligne=0.5, h_tete=0.45)
bloc(s, 8.4, 1.5, 4.33, 3.95, "Deux jeux de questions",
     ["40 de réglage : on règle le RAG dessus", "20 réservées : les scores clés", "Fuites et erreurs graves : sur toutes"], "oc")
legende(s, 5.65, "Source : RAPPORT.md de rag-exemple-vectoriel-k5-5954e822, section « Les scores clés ».", w=7.6)

# 16. COMPARAISON -------------------------------------------------------------------------------------
s = nouvelle("Niveau 4 · Bout en bout", "Passer de k = 5 à k = 3 : aucun écart n'est démontré",
             "On ne compare que des évaluations sur le même corpus, avec un seul réglage qui change. Un écart plus petit que la marge d'erreur ne prouve rien ; le test de McNemar dit si les questions gagnées et perdues peuvent venir du hasard. "
             "Ici un seul écart dépasse la marge : les passages nécessaires ramenés, ce qui est attendu avec moins de chunks. Score pondéré : aucune question gagnée, quatre perdues, mais p = 0,12.")
texte(s, L, 1.5, W, 0.4, "**Méthode :** mêmes questions, un seul réglage change, comparé question par question (McNemar).", sz=14)
tableau(s, L, 2.1, W, ["Score", "k = 5", "k = 3", "Écart", "L'écart est-il réel ?"],
        [["Bon passage ramené", "86 %", "75 %", "−11 points", "non prouvé : dans la marge"],
         ["Passages nécessaires ramenés", "81 %", "64 %", "−17 points", "oui : plus grand que la marge"],
         ["Réponses justes", "79 %", "83 %", "+4 points", "non prouvé : dans la marge"],
         ["Score pondéré", "80 %", "77 %", "−3 points", "non prouvé : dans la marge"],
         ["Temps de réponse médian", "7,4 s", "6,7 s", "−0,7 s", "—"]],
        [3.7, 1.2, 1.2, 1.7, 4.3], sz=13, h_ligne=0.45, h_tete=0.45, centre=(1, 2, 3), retenue=(1,))
bandeau(s, 5.0, 0.65, "**Lecture :** score pondéré : 0 question gagnée, 4 perdues, p = 0,12 : cela peut venir du hasard.")
texte(s, L, 5.85, W, 0.6, "**Autre comparaison :** sans réflexion du modèle, temps médian 7,4 s → 0,9 s ; réponses justes 79 % → 71 %, dans la marge.", sz=14)

# 17. DÉMO -----------------------------------------------------------------------------------------------
s = nouvelle("Démonstration", "kit evaluer produit un rapport que le métier sait lire",
             "Démonstration : lancer kit evaluer sur le RAG d'exemple, ou montrer une capture de la sortie du terminal. La commande appelle le RAG, enchaîne les quatre niveaux et écrit le rapport. "
             "À préparer : le service de modèles, Langfuse et le RAG doivent tourner. Le rapport liste d'abord les questions à regarder : erreurs graves et fuites, puis réponses fausses, puis passages perdus.")
bloc(s, L, 1.5, W, 1.65, "Une commande, tout le rapport",
     ["uv run kit importer corpus_annote/Corpus_evaluation_RAG.xlsx", "uv run kit evaluer", "uv run kit comparer <évaluation A> <évaluation B>"],
     "fonce", puces=False, sz=14)
tableau(s, L, 3.35, W, ["Ce qui est mesuré", "Résultat", "Ce que ça veut dire"],
        [["Bon passage ramené", "69 % (44 à 94 %)", "9 questions sur 13 : le bon passage est ramené"],
         ["Sait dire « je ne sais pas »", "100 %", "5 questions sans réponse sur 5 : le RAG s'abstient"],
         ["Fuites de droits", "0", "aucun document interdit n'a été ramené"],
         ["Erreurs graves", "1", "une réponse fausse sur une question grave (Q-046)"]],
        [3.2, 2.4, 6.5], sz=13, h_ligne=0.5, h_tete=0.45, centre=(1,))
texte(s, L, 6.0, W, 0.5, "Puis la liste des questions à regarder en premier, avec la raison du juge, point clé par point clé.", sz=14)

# 18. DÉCISION ---------------------------------------------------------------------------------------------
s = nouvelle("Choix et limites", "Pas de seuil automatique : le métier tranche",
             "Le choix le plus discutable de la méthode, et le plus assumé. Le service ne rend aucun feu vert : il écrit chaque score en une phrase. "
             "Des repères aident à lire les scores, par exemple 90 % de bon passage ramené et zéro fuite, mais ils ne décident pas : ils se règlent avec le métier, projet par projet.")
texte(s, L, 1.5, W, 0.4, "Fixe-t-on des seuils de mise en production dans le service ?", sz=18, couleur=BF, gras=True)
rect(s, L, 2.05, 5.9, 0.55, GF)
texte(s, L + 0.2, 2.05, 5.5, 0.55, "A · Seuils fixés à l'avance, décision automatique", sz=14, couleur=GT, anchor=MSO_ANCHOR.MIDDLE, apres=0)
rect(s, 6.83, 2.05, 5.9, 0.55, OF)
texte(s, 7.03, 2.05, 5.5, 0.55, "B · Scores en phrases, le métier tranche", sz=14, couleur=BLANC, gras=True, anchor=MSO_ANCHOR.MIDDLE, apres=0)
bloc_tranche(s, L, 2.9, bw, 3.6, "Le métier décide, à la lecture des scores",
             "Chaque score est écrit en une phrase. Les questions ratées se lisent avec.")
bloc(s, L + bw + bg, 2.9, bw, 3.6, "Ce que ça change",
     ["Pas de seuil à fixer d'avance", "Des repères aident à lire, ils ne décident pas", "L'équipe technique ne voit des questions réservées que les scores globaux"], "bc")
bloc(s, L + 2 * (bw + bg), 2.9, bw, 3.6, "À confirmer",
     ["Les repères, à fixer avec le métier", "Une application de sécurité peut exiger 95 %"], "gris")

# 19. LIMITES ------------------------------------------------------------------------------------------------
s = nouvelle("Choix et limites", "Ce qui n'est pas fait, et la suite",
             "Conclusion : la configuration minimale est en place et mesure les quatre niveaux. Les limites de l'exemple sont dites en clair. "
             "La suite est la configuration recommandée, et l'évaluation d'un graphe pour un RAG d'entreprise qui en aurait un.")
bloc(s, L, 1.5, bw, 3.6, "Fait",
     ["Quatre niveaux, rapport, comparaison", "Corpus annoté, import contrôlé", "Juge et vérification du juge", "Endpoints, RAG d'exemple branché"], "bc")
bloc(s, L + bw + bg, 1.5, bw, 3.6, "Limites de l'exemple",
     ["Métier simulé : entreprise fictive", "Juge non validé : 89 % pour 90 %", "20 questions réservées : marges larges", "Graphe retiré : rien de mesurable"], "oc")
bloc(s, L + 2 * (bw + bg), 1.5, bw, 3.6, "À venir",
     ["Configuration recommandée : nDCG, second avis de fidélité", "Marge par rééchantillonnage", "Suivi en production"], "bc")
bandeau(s, 5.35, 0.85, "**Plus tard :** évaluer un graphe ; le service garde ses deux contrôles, conformité à l'ontologie et justesse des relations.", "plus_tard")

# --- Ordre final : couverture, diapositives, dos de couverture ------------------------
ids = list(lst)
dos = ids[1]          # le dos de couverture du modèle était 2e dans la liste après suppression
lst.remove(dos)
lst.append(dos)
prs.part.rename_slide_parts([sid.rId for sid in lst])

prs.core_properties.title = "Évaluer un RAG de bout en bout"
prs.save(str(SORTIE))
print(f"{len(prs.slides)} diapositives -> {SORTIE}")
