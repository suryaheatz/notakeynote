"""Self-auditing filter for extracted slides: rejects over-cropped blanks, bad aspect ratios, and un-split sub-collages."""
import json, pathlib
import numpy as np
from PIL import Image

DECISIONS = pathlib.Path(r'C:\Users\surya\Downloads\taste-decisions.json')
SLIDES_DIR = pathlib.Path(r'C:\Users\surya\.gemini\antigravity\brain\553b7d5a-0928-4706-b902-92851648ce06\scratch\slides_cropped')
OUT = pathlib.Path(r'S:\Not a Keynote Plugin\notakeynote\taste\audited_slides.json')


def audit_one(path: pathlib.Path):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    ar = w / h
    # 1. Size & 16:9 / 16:10 aspect-ratio gate
    if w < 300 or h < 170:
        return False, f'too_small ({w}x{h})', {}
    if not (1.45 <= ar <= 1.98):
        return False, f'bad_aspect ({ar:.2f})', {}

    arr = np.asarray(im, dtype=np.float32)
    std = float(arr.std())
    gx = np.abs(np.diff(arr, axis=1, prepend=arr[:, :1, :])).mean(axis=2)
    gy = np.abs(np.diff(arr, axis=0, prepend=arr[:1, :, :])).mean(axis=2)
    edge_frac = float((np.maximum(gx, gy) > 12.0).mean())

    # 2. Blank / over-cropped fragment gate
    if std < 14.0 or edge_frac < 0.02:
        return False, f'blank_or_fragment (std={std:.1f}, edge={edge_frac:.3f})', {}

    # 3. Sub-collage (under-cropped) gate: check if center row & col are flat gutters
    mid_y_lo, mid_y_hi = int(h * 0.42), int(h * 0.58)
    mid_x_lo, mid_x_hi = int(w * 0.42), int(w * 0.58)
    row_prof = (np.maximum(gx, gy) > 10.0).mean(axis=1)
    col_prof = (np.maximum(gx, gy) > 10.0).mean(axis=0)
    has_h_gutter = float(row_prof[mid_y_lo:mid_y_hi].min()) < 0.005
    has_v_gutter = float(col_prof[mid_x_lo:mid_x_hi].min()) < 0.005
    if has_h_gutter and has_v_gutter and w >= 750:
        return False, 'sub_collage_2x2', {}

    # Extract color & whitespace metrics for the classifier
    lum = (0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]) / 255.0
    bg_is_dark = float(np.median(lum)) < 0.42
    # Quantize top colors (excluding near-bg)
    small = np.asarray(im.resize((48, 27), Image.BILINEAR), dtype=np.uint8).reshape(-1, 3)
    bg_rgb = np.median(np.vstack([arr[0], arr[-1]]), axis=0)
    # Approximate whitespace as fraction of pixels close to median background
    bg_dist = np.max(np.abs(arr - bg_rgb), axis=2)
    whitespace = float((bg_dist < 18.0).mean())

    # Pick most saturated non-bg color as accent hint
    mx = small.max(axis=1).astype(np.float32)
    mn = small.min(axis=1).astype(np.float32)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1.0), 0.0)
    acc_idx = int(np.argmax(sat))
    acc_rgb = [int(x) for x in small[acc_idx]] if sat[acc_idx] > 0.25 else [int(x) for x in bg_rgb]

    meta = {
        'w': w, 'h': h, 'ar': round(ar, 3),
        'bg_mode': 'dark' if bg_is_dark else 'light',
        'bg_hex': '#{:02x}{:02x}{:02x}'.format(*(int(x) for x in np.clip(bg_rgb, 0, 255))),
        'accent_hex': '#{:02x}{:02x}{:02x}'.format(*acc_rgb),
        'whitespace': round(whitespace, 3),
        'edge_density': round(edge_frac, 3),
    }
    return True, 'ok', meta


def main():
    dec = json.loads(DECISIONS.read_text(encoding='utf-8'))['decisions']
    accepted = [x['file'] for x in dec if x['verdict'] == 'accept']
    passed, failed = [], {}
    for name in accepted:
        p = SLIDES_DIR / name
        if not p.exists():
            continue
        ok, reason, meta = audit_one(p)
        if ok:
            passed.append({'file': name, 'pin': name.split('_')[0], **meta})
        else:
            key = reason.split(' ')[0]
            failed[key] = failed.get(key, 0) + 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({'accepted_total': len(accepted), 'audited_pass': len(passed), 'rejected_reasons': failed, 'slides': passed}, indent=2), encoding='utf-8')
    print(f'Audited {len(accepted)} accepted -> {len(passed)} valid slides; filtered out: {failed}')


if __name__ == '__main__':
    main()
