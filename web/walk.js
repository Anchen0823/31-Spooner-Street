// World space is Blender's: +Y points into the house and Z is the foot height.
const radius = 0.22, height = 1.72, upstairs = 3.35
const bottom = 2.55, landing = 6.85

// A closed door occupies the gap between two wall colliders from model/house.py.
// [id, axis of travel, centre along that axis, first jamb, second jamb]
const gates = [
  ['front', 'y', 0, -0.725, 0.725],
  ['back', 'y', 9, -0.62, 0.62],
  ['west', 'x', -6, 3.75, 4.95],
  ['east', 'x', 6, 3.75, 4.95],
  ['garage', 'y', 3.6, -10.47, -6.43],
  ['shed', 'x', -10.9, 4.42, 5.52],
  ['screen', 'y', 1.1, 7.215, 8.265]
]

function ground(x, y, previous) {
  const ax = Math.abs(x)
  // The bath floor overlaps the first steps in plan, but not in height.
  if (ax < 0.78 && y >= bottom && y < landing && (y >= 3.1 || previous < 1)) {
    return upstairs * (y - bottom) / (landing - bottom)
  }
  if (previous >= upstairs - 0.2) return upstairs
  if (ax <= 6 && y >= 0 && y <= 9) return 0
  if (x >= -10.9 && x <= -6 && y >= 3.6 && y <= 10) return 0
  if (x >= 6 && x <= 9.48 && y >= 1.1 && y <= 7.6) return 0
  if (ax < 1.06 && y > -1.14 && y < 10.14) {
    return y < -0.62 || y > 9.62 ? -0.15 : 0
  }
  if (ax < 0.92 && y >= -8 && y < 0) return -0.1 + y * 0.016
  if (x > -10.65 && x < -6.25 && y >= -8 && y < 3.6) {
    return -0.08 + (y + 2.18) * 0.0135
  }
  if (y < -10 && y > -17) return -0.4
  if (y <= -8 && y >= -19) {
    if (y >= -10 && x > -10.65 && x < -6.25) return -0.27 + 0.06 * (y + 8)
    return -0.27
  }
  return -0.28
}

function step(p, x, y, blocks, opened) {
  if (Math.abs(x) > 14.55 || y < -20 || y > 14.55) return
  const z = ground(x, y, p.z)
  if (Math.abs(p.z - z) > 0.3) return

  // Block the ground-floor back of the staircase, while allowing descent
  // from the upper landing. The railings continue below the upper slab.
  const ax = Math.abs(x)
  if (z < 0.1 && ax < 0.78 + radius && y > 6.84 && y < 6.88 + radius) return
  if (y > bottom - radius && y < landing && ax > 0.65 - radius &&
      ax < 0.72 + radius && z < upstairs) return

  for (let i = 0; i < blocks.length; i++) {
    const b = blocks[i]
    if (b[5] <= z || b[4] >= z + height) continue
    const dx = Math.max(b[0] - x, x - b[2], 0)
    if (dx >= radius) continue
    const dy = Math.max(b[1] - y, y - b[3], 0)
    if (dx * dx + dy * dy < radius * radius) return
  }
  if (z < 2.54) {
    for (const [id, axis, wall, left, right] of gates) {
      if (opened.has(id)) continue
      const u = axis === 'x' ? y : x
      if (u < left - radius || u > right + radius) continue
      const d = (axis === 'x' ? x : y) - wall
      if (Math.abs(d) >= radius + 0.08) continue
      // A door can be closed while straddling the sill. Allow retreat only.
      const from = p[axis] - wall
      if (from * d < 0 || Math.abs(d) <= Math.abs(from)) return
    }
  }
  p.x = x
  p.y = y
  p.z = z
}

/** Slide along obstacles, splitting large deltas so a frame hitch can't skip a wall. */
export function move(p, dx, dy, blocks, opened) {
  const count = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) / 0.1))
  for (let i = 0; i < count; i++) {
    if (dx) step(p, p.x + dx / count, p.y, blocks, opened)
    if (dy) step(p, p.x, p.y + dy / count, blocks, opened)
  }
}
