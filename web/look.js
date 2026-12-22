// Mouse look uses relative motion even at the edge of the desktop. A released
// pointer is reserved for the HUD. Touch and pen keep their own gesture state.
export function bindLook(canvas, panel, rotate, zoom, updateHint) {
  let walking = false, active = true, pending = false, previous = null
  let resume = false, lastPointer = matchMedia('(pointer:coarse)').matches ? 'touch' : 'mouse'
  const fingers = new Map()
  const locked = () => document.pointerLockElement === canvas
  const hint = () => updateHint(locked(), active, lastPointer !== 'mouse')
  const release = () => {
    active = false
    previous = null
    fingers.clear()
    if (locked()) document.exitPointerLock()
    hint()
  }
  const fallback = () => {
    pending = false
    previous = null
    hint()
  }
  function capture() {
    if (lastPointer !== 'mouse' || panel.open) return
    active = true
    previous = null
    hint()
    if (!canvas.requestPointerLock || locked() || pending) return
    pending = true
    try {
      // Older implementations only emit pointerlockerror on denial.
      canvas.requestPointerLock()?.catch(fallback)
    } catch {
      fallback()
    }
  }
  document.addEventListener('pointerlockerror', fallback)
  document.addEventListener('pointerlockchange', () => {
    pending = false
    previous = null
    if (locked() && (!active || panel.open)) return release()
    if (!locked() && walking) active = false
    hint()
  })
  document.addEventListener('pointerdown', e => {
    lastPointer = e.pointerType || 'mouse'
  }, true)
  document.addEventListener('mousemove', e => {
    if (locked() && active && !panel.open) rotate(e.movementX, e.movementY, false)
  })
  canvas.addEventListener('pointerleave', () => { previous = null })
  // Only the scene consumes touch gestures. Suppress a synthetic mouse click
  // and browser fling handling after a fast swipe, leaving the HUD touchable.
  canvas.addEventListener('touchstart', e => e.preventDefault(), {passive:false})
  canvas.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse') {
      if (!e.button && !locked()) capture()
      return
    }
    canvas.setPointerCapture(e.pointerId)
    fingers.set(e.pointerId, {x:e.clientX,y:e.clientY})
  })
  const distance = () => {
    const [a,b] = fingers.values()
    return Math.hypot(a.x-b.x, a.y-b.y)
  }
  canvas.addEventListener('pointermove', e => {
    if (panel.open || locked()) return
    const point = {x:e.clientX,y:e.clientY}
    if (e.pointerType === 'mouse') {
      // Browsers without Pointer Lock still support looking without pressing a button.
      if (!active || pending) return
      if (previous) rotate(point.x-previous.x, point.y-previous.y, false)
      previous = point
      return
    }
    const old = fingers.get(e.pointerId)
    if (!old) return
    const gap = fingers.size === 2 && !walking && distance()
    fingers.set(e.pointerId, point)
    if (gap) zoom(gap / Math.max(1,distance()))
    else rotate(point.x-old.x, point.y-old.y, true)
  })
  canvas.addEventListener('lostpointercapture', e => fingers.delete(e.pointerId))
  window.addEventListener('blur', () => {
    if (walking || locked()) release()
    if (!walking) active = true
    previous = null
  })
  // Relock within the same user gesture that dismissed a map, chat or roster.
  // Escape / browser-driven dismissal leaves the cursor available.
  panel.addEventListener('beforetoggle', e => {
    if (e.newState === 'open') {
      resume = locked() || (walking && active)
      release()
    }
  })
  panel.addEventListener('click', () => {
    if (panel.open) return
    if (resume && walking) capture()
    resume = false
  })
  panel.addEventListener('close', () => {
    resume = false
    if (!walking) active = true
    hint()
  })
  return {
    navigate(inside) {
      walking = inside
      resume = false
      release()
      if (inside) capture()
      else active = true
      hint()
    },
    escape() {
      if (locked() || (walking && active && lastPointer === 'mouse')) {
        release()
        if (!walking) active = true
        return true
      }
      return false
    }
  }
}
