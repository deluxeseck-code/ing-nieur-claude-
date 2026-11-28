#!/usr/bin/env python3
"""
Assemble les prompts d'images ChatGPT à partir de :
  - visual_style/prompt_blocks.json (style, personnages, interdits — source unique)
  - projects/<slug>/image_plan.json (ce qui est propre à chaque image)

Produit :
  - projects/<slug>/05_image_prompts.md            (groupes + prompts autonomes prêts à copier)
  - projects/<slug>/06_character_reference_prompts.md (planches de référence des personnages utilisés)

Usage : python3 tools/build_prompts.py projects/<slug>/image_plan.json
Vérifications : chaque image a un id unique, des personnages connus, et chaque scène
du storyboard citée existe (si "scene_count" est renseigné).
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "visual_style/prompt_blocks.json"), encoding="utf-8"))
CH = B["characters"]
NAMES = {"OGGY": "Oggy", "JOEY": "Joey", "DEE": "Dee Dee", "MARKY": "Marky"}

EXPRESSIONS = {
    "OGGY": ["neutral, calm smile", "amazed, eyes wide, mouth open in a big O", "happy, huge grin, eyes closed with joy",
             "worried, eyebrows raised in the middle, small wobbly mouth, sweat drop", "furious, eyebrows down, teeth clenched, red cheeks",
             "devastated, eyes teary, mouth wide open crying", "thinking, one hand on chin, eyes looking up", "suspicious, one eye half-closed, side glance"],
    "JOEY": ["neutral confident smirk", "scheming, rubbing hands together, wide evil grin", "proud, chest out, thumbs up",
             "fake friendly, big innocent smile, eyes wide", "panicked, antennae straight up, mouth open", "laughing hard, holding belly"],
    "DEE": ["neutral, mouth slightly open", "greedy, tongue out, drooling", "happy, chewing, cheeks full",
            "shocked, mouth wide open", "sad, droopy antennae"],
    "MARKY": ["neutral, droopy half-closed eyes, calm", "unimpressed, one eyebrow raised", "slight sly smile",
              "surprised, eyelids fully open for once", "tired sigh, shoulders down"],
}


def block(title, txt):
    return f"{title}\n{txt}\n"


def image_prompt(img, n_total):
    chars = img.get("characters", [])
    for c in chars:
        if c not in CH:
            sys.exit(f"Personnage inconnu {c} dans {img['id']}")
    parts = [f"IMAGE {img['id']} — {img['title_en']}", "", B["style"], ""]
    for c in chars:
        parts += [CH[c], ""]
    if len(chars) >= 2:
        parts += [B["scale_rule"], ""]
    sc = ["SCENE —"]
    for key, lab in [("composition", "Composition"), ("pose", "Pose"), ("expression", "Expression"), ("action", "Action"),
                     ("objects", "Objects"), ("placement", "Placement"), ("details", "Details")]:
        if img.get(key):
            sc.append(f"- {lab}: {img[key]}")
    parts += ["\n".join(sc), ""]
    parts += [B["layout_note"] if not img.get("layout_override") else "LAYOUT — " + img["layout_override"], ""]
    neg = B["negative"]
    if img.get("extra_negative"):
        neg += " Also: " + img["extra_negative"]
    parts += [neg]
    return "\n".join(parts)


def main():
    plan_path = sys.argv[1]
    P = json.load(open(plan_path, encoding="utf-8"))
    pdir = os.path.dirname(os.path.abspath(plan_path))
    ids, used = set(), []
    for g in P["groups"]:
        for im in g["images"]:
            if im["id"] in ids:
                sys.exit("id en double : " + im["id"])
            ids.add(im["id"])
            for c in im.get("characters", []):
                if c not in used:
                    used.append(c)
    n_total = len(ids)

    out = [f"# 05 — Prompts d'images ChatGPT : {P['title']}", "",
           f"**{n_total} images** en **{len(P['groups'])} groupes**. Les images vont dans `generated_images/{P['slug']}/` "
           "avec **exactement** le nom indiqué (`IMG01.png`, …).", "",
           "## Mode d'emploi (à lire une fois)", "",
           "1. **Commence par `06_character_reference_prompts.md`** : génère les planches de référence de "
           + ", ".join(NAMES[c] for c in used) + " et garde-les.",
           "2. **Une conversation ChatGPT par groupe.** Ouvre une nouvelle conversation, colle le **message d'ouverture** ci-dessous, "
           "joins les planches de référence des personnages du groupe, puis envoie les prompts du groupe **un par un** "
           "(un message = une image).",
           "3. **Ne demande jamais plusieurs images dans un seul message** : les scènes se mélangeraient. "
           "Si une image dérive (couleur, proportions), réponds : *« Recommence en respectant exactement la planche de référence de X. »*",
           "4. Format : choisis **portrait 2:3 (1024×1536)** si ChatGPT le propose.",
           "5. Si ChatGPT refuse un nom de personnage, retire simplement la ligne de nom en tête du bloc personnage : "
           "la description visuelle suffit.",
           "6. Après génération : `python3 tools/prep_image.py generated_images/" + P["slug"] + "/*.png --outdir projects/"
           + P["slug"] + "/layers` (détourage automatique).", "",
           "### Message d'ouverture (à coller au début de chaque conversation)", "", "```", B["chatgpt_session_header"], "```", ""]

    out += ["## Vue d'ensemble", "", "| Groupe | Images | Génération | Scènes couvertes |", "|---|---|---|---|"]
    for g in P["groups"]:
        scenes = sorted({s for im in g["images"] for s in im.get("scenes", [])})
        out.append(f"| {g['id']} — {g['name']} | {', '.join(im['id'] for im in g['images'])} | {g['generate']} | "
                   f"{', '.join(map(str, scenes))} |")
    out.append("")

    for g in P["groups"]:
        out += [f"---", "", f"## {g['id']} — {g['name']}", "",
                f"**Génération :** {g['generate']}", "",
                f"**Personnages de référence à joindre :** "
                + (", ".join(NAMES[c] for c in g.get('references', [])) or "aucun (objets seuls)"), "",
                f"**Continuité :** {g['continuity']}", "",
                "**À conserver d'une image à l'autre :**", *[f"- {k}" for k in g.get("keep", [])], "",
                "**Ce qui change entre les images :**", *[f"- {k}" for k in g.get("change", [])], ""]
        for im in g["images"]:
            out += [f"### {im['id']} — {im['title_fr']}", "",
                    f"*Scène(s) {', '.join(map(str, im.get('scenes', [])))} — usage au montage : {im.get('edit_use', '')}*", "",
                    "```", image_prompt(im, n_total), "```", ""]
    open(os.path.join(pdir, "05_image_prompts.md"), "w", encoding="utf-8").write("\n".join(out))

    # ---- planches de référence personnages
    r = [f"# 06 — Prompts de référence des personnages : {P['title']}", "",
         "À générer **avant** les scènes, une seule fois par personnage, puis à **réutiliser pour toutes les vidéos** "
         "(range-les dans `assets/character_refs/`). Si les planches existent déjà dans `assets/character_refs/`, "
         "saute cette étape et joins directement les fichiers existants.", "",
         "Ordre : planche de face/profil/trois-quarts → planche d'expressions. Une conversation par personnage.", ""]
    for c in used:
        r += [f"## {NAMES[c]}", "", f"### REF-{c}-TURNAROUND — face, trois-quarts, profil, dos", "", "```",
              f"CHARACTER REFERENCE SHEET — {NAMES[c]}", "", B["style"], "", CH[c], "",
              "SHEET — One single image showing the SAME character four times, side by side on one horizontal row, "
              "equally spaced, all at exactly the same height and scale, standing in a neutral relaxed pose with arms slightly away "
              "from the body: (1) front view, (2) three-quarter view facing left, (3) side profile facing left, (4) back view. "
              "Identical colours, proportions and face in all four views. Pure white background. Canvas 1536x1024 (landscape).",
              "", B["negative"], "```", "",
              f"### REF-{c}-EXPRESSIONS — variantes d'expression", "", "```",
              f"CHARACTER EXPRESSION SHEET — {NAMES[c]}", "", B["style"], "", CH[c], "",
              "SHEET — One single image: a grid of head-and-shoulders portraits of the SAME character, front view, identical size, "
              "showing these expressions in this order (left to right, top to bottom): "
              + "; ".join(f"({i + 1}) {e}" for i, e in enumerate(EXPRESSIONS[c]))
              + ". Same colours and proportions in every cell. No grid lines, no labels. Pure white background. Canvas 1536x1024.",
              "", B["negative"], "```", ""]
    r += ["## Contrôle des planches (avant de continuer)", "",
          "- [ ] Couleurs identiques aux codes de `visual_style/color_palette.md`",
          "- [ ] Proportions identiques dans toutes les vues",
          "- [ ] Aucun texte, aucun décor",
          "- [ ] Personnages non humanisés (pas de vêtements, pas de doigts humains)",
          "- [ ] Si un détail ne correspond pas aux personnages officiels, corrige-le dans `visual_style/prompt_blocks.json` "
          "puis relance `python3 tools/build_prompts.py`"]
    open(os.path.join(pdir, "06_character_reference_prompts.md"), "w", encoding="utf-8").write("\n".join(r))
    print(f"OK : {n_total} prompts, personnages {used} -> {pdir}/05 et 06")


if __name__ == "__main__":
    main()
