// Fullscreen and landscape on phones.
// - Android (Chrome): the first tap asks for fullscreen (hides the browser bars), then locks the
//   screen to landscape. Both only work from a tap, which is why the game starts with "tap to start".
// - iPhone (Safari): web pages can't go fullscreen or lock rotation. Opened from the home screen
//   (Share > Add to Home Screen) the manifest gives fullscreen and landscape instead.
// - Held upright, index.html covers the game with "Turn your phone sideways"; portrait() lets the
//   game pause meanwhile.
const portraitQuery = matchMedia('(orientation: portrait) and (pointer: coarse)');

export const portrait = () => portraitQuery.matches;

export const isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
export const standalone = matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches || navigator.standalone === true;

export async function goFullscreen() {
  if (!matchMedia('(pointer: coarse)').matches) return; // desktop: leave the window alone
  try {
    if (document.fullscreenEnabled && !document.fullscreenElement) {
      await document.documentElement.requestFullscreen({ navigationUI: 'hide' });
    }
    await screen.orientation?.lock?.('landscape');
  } catch {
    // not supported here (iPhone Safari, some browsers): the rotate overlay still covers portrait
  }
}

// Turns a pointer position into game pixels, whatever size the canvas is shown at.
export function pointerToGame(canvas, view) {
  return (cx, cy) => {
    const r = canvas.getBoundingClientRect();
    return { x: ((cx - r.left) / r.width) * view.width, y: ((cy - r.top) / r.height) * view.height };
  };
}
