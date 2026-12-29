"""Recommend & filter notakeynote style groups from user brief attributes."""
import argparse, json, pathlib

GROUPS_PATH = pathlib.Path(__file__).resolve().parent / 'groups.json'


def recommend(deck_type=None, density=None, whitespace=None, bg_mode=None):
    groups = json.loads(GROUPS_PATH.read_text(encoding='utf-8'))['groups']
    scored = []
    for gid, g in groups.items():
        score = 0
        reasons = []
        if deck_type and any(deck_type.lower() in dt for dt in g['deck_types']):
            score += 3
            reasons.append(f'fits {deck_type}')
        if density and g['density_profile'].get(density, 0) > 0:
            score += 2
            reasons.append(f'supports {density} ({g["density_profile"][density]} exemplars)')
        if whitespace and g['whitespace_profile'].get(whitespace, 0) > 0:
            score += 2
            reasons.append(f'matches {whitespace} whitespace')
        if bg_mode and g['bg_mode_profile'].get(bg_mode, 0) > 0:
            score += 1
            reasons.append(f'has {bg_mode} slides')
        scored.append((score, gid, g, reasons))
    scored.sort(key=lambda x: (-x[0], -x[2]['slide_count']))
    return scored


def main():
    ap = argparse.ArgumentParser(description='Suggest style groups from user brief answers.')
    ap.add_argument('--deck-type', help='e.g. pitch-deck, agency-proposal, executive-report, workshop')
    ap.add_argument('--density', choices=['data-heavy', 'image-heavy', 'text-heavy', 'balanced'])
    ap.add_argument('--whitespace', choices=['airy', 'balanced', 'tight-bento'])
    ap.add_argument('--bg-mode', choices=['light', 'dark'])
    args = ap.parse_args()

    for score, gid, g, reasons in recommend(args.deck_type, args.density, args.whitespace, args.bg_mode):
        why = '; '.join(reasons) if reasons else 'general match'
        print(f"[{score}] {g['label']} ({gid}) | locked font: {g['font_family']} | {g['slide_count']} slides | layouts: {', '.join(g['arrangements'])} | {why}")


if __name__ == '__main__':
    main()
