"""Classify all 717 audited slides by color, whitespace, density, arrangement, and deck type into taste/catalog.json and taste/groups.json."""
import collections, colorsys, json, pathlib

ROOT = pathlib.Path(r'S:\Not a Keynote Plugin\notakeynote\taste')
AUDITED = ROOT / 'audited_slides.json'
FONTS = json.loads((ROOT / 'fonts.json').read_text(encoding='utf-8'))['voices']


def hex_to_hsl(hx: str):
    hx = hx.lstrip('#')
    r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360.0, s, l


def classify_color_group(bg_mode: str, accent_hex: str):
    h, s, l = hex_to_hsl(accent_hex)
    if s < 0.18:
        return 'mono-swiss'
    if 52 <= h <= 92 and s >= 0.45:
        return 'editorial-volt'
    if (h < 35 or h >= 335) and s >= 0.40:
        return 'swiss-vermilion'
    if 92 < h <= 168 and s >= 0.25:
        return 'forest-editorial'
    if 195 <= h <= 255 and s >= 0.30:
        return 'cobalt-bento'
    return 'editorial-volt' if bg_mode == 'dark' else 'swiss-vermilion'


def classify_whitespace(ws: float):
    if ws >= 0.65:
        return 'airy'
    if ws >= 0.42:
        return 'balanced'
    return 'tight-bento'


def classify_density(ws: float, edge: float):
    if ws < 0.38 and edge > 0.11:
        return 'image-heavy'
    if edge > 0.13:
        return 'data-heavy'
    if ws >= 0.62 and edge < 0.08:
        return 'text-heavy'
    return 'balanced'


GROUP_META = {
    'editorial-volt': {
        'label': 'Editorial Volt',
        'font_voice': 'tight-grotesk-edgy',
        'font_family': FONTS['tight-grotesk-edgy']['family'],
        'deck_types': ['agency-proposal', 'pitch-deck', 'product-launch', 'creative-workshop'],
        'arrangements': ['ly-pillars-4-num', 'ly-bento-asymmetric', 'ly-kpi-bento', 'ly-bottom-title'],
        'description': 'High-contrast acid volt + obsidian + warm stone, tight grotesk type, mixed photo-in-card bento.'
    },
    'swiss-vermilion': {
        'label': 'Swiss Vermilion',
        'font_voice': 'swiss-editorial',
        'font_family': FONTS['swiss-editorial']['family'],
        'deck_types': ['executive-report', 'agency-proposal', 'strategy-deck', 'workshop'],
        'arrangements': ['ly-swiss-divider', 'ly-stat-rows', 'ly-bottom-title', 'ly-quote'],
        'description': 'Warm paper & charcoal with bold vermilion accents, strict Swiss gridlines, oversized numerals.'
    },
    'cobalt-bento': {
        'label': 'Cobalt Bento',
        'font_voice': 'saas-bento',
        'font_family': FONTS['saas-bento']['family'],
        'deck_types': ['pitch-deck', 'saas-product', 'investor-update', 'training'],
        'arrangements': ['ly-bento-asymmetric', 'ly-kpi-bento', 'ly-2col', 'ly-split-stack'],
        'description': 'Crisp white & deep navy with cobalt blue accents, SaaS bento cards, clean metric callouts.'
    },
    'forest-editorial': {
        'label': 'Forest Editorial',
        'font_voice': 'executive-warm',
        'font_family': FONTS['executive-warm']['family'],
        'deck_types': ['executive-report', 'esg-sustainability', 'research-brief', 'workshop'],
        'arrangements': ['ly-stat-rows', 'ly-2col', 'ly-pillars-4-num', 'ly-quote'],
        'description': 'Deep pine & soft sage surfaces, calm executive hierarchy, generous breathing room.'
    },
    'mono-swiss': {
        'label': 'Mono Swiss',
        'font_voice': 'swiss-neutral',
        'font_family': FONTS['swiss-neutral']['family'],
        'deck_types': ['minimal-pitch', 'architecture-portfolio', 'executive-brief', 'design-review'],
        'arrangements': ['ly-swiss-divider', 'ly-split-stack', 'ly-stat-hero', 'ly-quote'],
        'description': 'Strict monochrome black/white/stone, 1px hairline dividers, giant section numerals.'
    },
}


def main():
    slides = json.loads(AUDITED.read_text(encoding='utf-8'))['slides']
    catalog = []
    by_group = collections.defaultdict(list)

    for s in slides:
        grp = classify_color_group(s['bg_mode'], s['accent_hex'])
        ws_bucket = classify_whitespace(s['whitespace'])
        dens = classify_density(s['whitespace'], s['edge_density'])
        rec = {
            **s,
            'group': grp,
            'font_voice': GROUP_META[grp]['font_voice'],
            'font_family': GROUP_META[grp]['font_family'],
            'whitespace_bucket': ws_bucket,
            'content_density': dens,
        }
        catalog.append(rec)
        by_group[grp].append(rec)

    groups_out = {}
    for gid, meta in GROUP_META.items():
        items = by_group[gid]
        ws_dist = dict(collections.Counter(x['whitespace_bucket'] for x in items))
        dens_dist = dict(collections.Counter(x['content_density'] for x in items))
        bg_dist = dict(collections.Counter(x['bg_mode'] for x in items))
        groups_out[gid] = {
            **meta,
            'slide_count': len(items),
            'whitespace_profile': ws_dist,
            'density_profile': dens_dist,
            'bg_mode_profile': bg_dist,
            'sample_slides': [x['file'] for x in items[:8]],
        }

    (ROOT / 'catalog.json').write_text(json.dumps({'total': len(catalog), 'slides': catalog}, indent=2), encoding='utf-8')
    (ROOT / 'groups.json').write_text(json.dumps({'rule': 'Layouts can be adopted across groups and colors adapted, but each group font_family is locked.', 'groups': groups_out}, indent=2), encoding='utf-8')
    print(f'Classified {len(catalog)} slides into {len(groups_out)} groups:')
    for gid, g in groups_out.items():
        print(f"  - {gid:18s}: {g['slide_count']:3d} slides | font={g['font_family']} | ws={g['whitespace_profile']} | density={g['density_profile']}")


if __name__ == '__main__':
    main()
