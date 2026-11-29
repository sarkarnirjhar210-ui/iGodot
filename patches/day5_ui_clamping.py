from pathlib import Path
import re

# Clamp all embedded popup windows (FileDialog, Settings, etc.) to the iPad screen bounds
window_cpp = Path("scene/main/window.cpp")
if not window_cpp.exists():
    raise RuntimeError("Could not find scene/main/window.cpp")

text = window_cpp.read_text()
if "igodot_clamp_popup" not in text:
    pattern = re.compile(r'(void\s+Window::popup\s*\(\s*const\s+Rect2i\s*&\s*p_screen_rect\s*\)\s*\{)')
    inject = r"""
#ifdef IOS_ENABLED
	// igodot_clamp_popup: prevent FileDialog and other popups from overflowing the iPad screen
	if (Viewport *emb = get_embedder()) {
		Size2i max_sz = Size2i(emb->get_visible_rect().size) - Size2i(24, 24);
		if (max_sz.x > 200 && max_sz.y > 200) {
			set_max_size(max_sz);
		}
	}
#endif"""
    new_text, count = pattern.subn(lambda m: m.group(1) + inject, text, count=1)
    if count == 0:
        raise RuntimeError("Could not find Window::popup in scene/main/window.cpp")
    window_cpp.write_text(new_text)
    print("Patched Window::popup() screen clamping in scene/main/window.cpp")
