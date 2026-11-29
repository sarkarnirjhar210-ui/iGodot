from pathlib import Path
import re

# 1. Clamp all embedded popup windows to the iPad screen bounds
window_cpp = Path("scene/main/window.cpp")
if not window_cpp.exists():
    raise RuntimeError("Could not find scene/main/window.cpp")

text = window_cpp.read_text()
if "igodot_clamp_popup" not in text:
    pattern = re.compile(r'(void\s+Window::popup\s*\(\s*const\s+Rect2i\s*&\s*p_screen_rect\s*\)\s*\{)')
    inject = r"""
#ifdef IOS_ENABLED
	// igodot_clamp_popup: prevent popups from overflowing the iPad screen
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

# 2. Stop FileDialog's Path bar from stretching the dialog wider than the iPad screen
fd_cpp = Path("scene/gui/file_dialog.cpp")
if fd_cpp.exists():
    text = fd_cpp.read_text()
    if "igodot_fd_clip" not in text:
        fd_pat = re.compile(r'(dir\s*=\s*memnew\s*\(\s*LineEdit\s*\)\s*;)')
        fd_inj = r"""
#ifdef IOS_ENABLED
	// igodot_fd_clip: keep long iOS container paths from overflowing the dialog
	dir->set_expand_to_text_length_enabled(false);
	dir->set_custom_minimum_size(Size2(60, 0));
#endif"""
        new_text, count = fd_pat.subn(lambda m: m.group(1) + fd_inj, text, count=1)
        if count > 0:
            fd_cpp.write_text(new_text)
            print("Patched FileDialog path bar width in scene/gui/file_dialog.cpp")
