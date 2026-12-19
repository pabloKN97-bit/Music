def apply_blur(pb, amount, max_size=1280):
    """Aplica desenfoque progresivo (0 = nítido, 100 = muy borroso) conservando la proporción."""
    amount = max(0, min(100, int(amount)))
    if amount <= 0:
        return pb
    w, h = pb.get_width(), pb.get_height()
    if w <= 0 or h <= 0:
        return pb
    scale = min(1.0, max_size / max(w, h))
    base_w = max(1, round(w * scale))
    base_h = max(1, round(h * scale))
    base = pb if (base_w, base_h) == (w, h) else pb.scale_simple(base_w, base_h, GdkPixbuf.InterpType.BILINEAR)

    ratio = max(4, round(180 - amount * 1.72))  # lado menor de la reducción intermedia
    short = min(base_w, base_h)
    if short <= ratio:
        return base
    sw = max(1, round(base_w * ratio / short))
    sh = max(1, round(base_h * ratio / short))
    small = base.scale_simple(sw, sh, GdkPixbuf.InterpType.BILINEAR)
    return small.scale_simple(base_w, base_h, GdkPixbuf.InterpType.BILINEAR)

    
