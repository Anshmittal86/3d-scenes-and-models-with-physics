"""How the pigeon moves: a timeline of behaviours turned into a pose for every instant.
Numbers from studies of rock pigeons: walking head thrust ~5 cm, 5-8 times a second, head held still in space between thrusts;
level flight ~8.6 wingbeats/s, more during takeoff; landing with body, tail and wings turned near-vertical to brake.
    from chaal import Kahani;  K = Kahani(script);  P = K.pose(t)      # P is a dict for Kabootar.pose
A script is a list of (kind, seconds, options):  ('walk', 2.0, dict(speed=18)), ('peck', .5, {}), ('look', .6, dict(yaw=35)),
('takeoff', .25, {}), ('fly', 1.8, dict(to=(x, y, z))), ('land', .9, {}), ('settle', .8, {})."""
import numpy as np

def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t

class Kahani:
    def __init__(self, script, start=(0., 0., 0.), heading=90.):
        self.items = []; t = 0.; pos = np.array(start, float); yaw = heading
        for kind, dur, opt in script:
            it = dict(kind=kind, t0=t, t1=t + dur, opt=opt, p0=pos.copy(), yaw0=yaw)
            if kind == 'walk':
                sp = opt.get('speed', 18.); yaw = opt.get('yaw', yaw); d = np.array([np.sin(np.radians(yaw)), -np.cos(np.radians(yaw)), 0])
                it['dir'] = d; it['speed'] = sp; pos = pos + d * sp * dur; it['yaw0'] = yaw
            elif kind == 'fly':
                to = np.array(opt['to'], float); it['to'] = to; d = to - pos; it['yaw1'] = np.degrees(np.arctan2(d[0], -d[1])); pos = to.copy(); yaw = it['yaw1']
            it['p1'] = pos.copy(); it['yaw1'] = yaw; self.items.append(it); t += dur
        self.T = t

    def pose(self, t):
        it = next((i for i in self.items if i['t0'] <= t < i['t1']), self.items[-1]); u = (t - it['t0']) / (it['t1'] - it['t0'])
        return getattr(self, '_' + it['kind'])(it, t - it['t0'], min(u, 1.), t)

    # -- common standing pose with gentle breathing and small idle head turns
    def _base(self, it, pos, yaw, t):
        return dict(pos=tuple(pos), yaw=yaw, pitch=28 + .8 * np.sin(t * 2 * np.pi * .9), neck=(0, 0, .15 * np.sin(t * 5.7)), feet=self._stand(pos, yaw))

    def _stand(self, pos, yaw):
        R = np.radians(yaw); side = np.array([np.cos(R), np.sin(R), 0]); return [tuple(pos + side * 1.8), tuple(pos - side * 1.8)]

    def _walk(self, it, s, u, t):
        d = it['dir']; v = it['speed']; Ts = .26                                               # one step every 0.26 s, 4.7 cm each
        p = it['p0'] + d * v * s; yaw = it['yaw0']; R = np.radians(yaw); side = np.array([np.cos(R), np.sin(R), 0])
        L = v * Ts; k = s / Ts; n = np.floor(k); f = k - n
        feet = []
        for i, sg in enumerate((1, -1)):
            # foot i swings during its own steps (alternating), else stays planted
            own = (n % 2 == i); plant_s = (n + (0 if own else 0)) * L
            if own:                                                                            # swinging: from one plant to the next
                a = (n - 1) * L; b = (n + 1) * L; ff = ss(f); sx = lerp(a, b, ff) + L * .5; lift = 1.4 * np.sin(np.pi * f)
            else:
                last = n if (n % 2 != i) else n - 1; sx = last * L + L * .5; lift = 0
            gp = it['p0'] + d * sx + side * sg * 1.7; feet.append((gp[0], gp[1], lift))
        # head: held still in space for 60% of the step, thrust forward in the rest
        hold = .6; base_head = it['p0'] + d * (n * L)
        hs = n * L + (0 if f < hold else L * ss((f - hold) / (1 - hold)))
        fwd_off = hs - v * s + L * .35                                                           # head ahead of its rest place (cm)
        P = dict(pos=tuple(p + (0, 0, .25 * np.cos(4 * np.pi * k))), yaw=yaw, pitch=26 + 1.5 * np.sin(2 * np.pi * k),
                 neck=(0, -fwd_off, .2 * np.sin(2 * np.pi * k)), feet=feet, tail_pitch=2 * np.sin(2 * np.pi * k))
        return P

    def _peck(self, it, s, u, t):
        P = self._base(it, it['p0'], it['yaw0'], t); n = it['opt'].get('n', 2); k = u * n; f = k - np.floor(k)
        dn = ss(f / .35) * (1 - ss((f - .55) / .45))                                             # quick down, short hold, back up
        P.update(pitch=28 - 34 * dn, neck=(0, -1.8 * dn, -5.2 * dn), head_pitch=38 * dn); return P

    def _look(self, it, s, u, t):
        P = self._base(it, it['p0'], it['yaw0'], t); y = it['opt'].get('yaw', 35)
        P.update(head_yaw=y * ss(u / .3) - 2 * y * ss((u - .45) / .3) + y * ss((u - .85) / .15)); return P

    def _takeoff(self, it, s, u, t):
        P = self._base(it, it['p0'], it['yaw0'], t)                                               # crouch, then spring and open the wings
        c = ss(u / .55) * (1 - ss((u - .55) / .2)); P.update(crouch=1.8 * c, pitch=28 - 10 * c, spread=ss((u - .45) / .45), flap=40 * ss((u - .5) / .5), tail_spread=.5 * u)
        return P

    def _wings(self, t, hz, amp, mid=8, plane=0.):
        ph = (t * hz) % 1.; down = ph < .55                                                      # downstroke a bit longer than the upstroke
        x = ph / .55 if down else (ph - .55) / .45
        flap = mid + amp * (np.cos(np.pi * x) if down else -np.cos(np.pi * x))
        spread = 1. if down else 1 - .42 * np.sin(np.pi * x)                                      # the hand folds in on the way up
        twist = (-14 if down else 10) * np.sin(np.pi * x); return flap, spread, twist

    def _fly(self, it, s, u, t):
        p0, p1 = it['p0'], it['to']; d = p1 - p0; up = np.array([0, 0, max(30., d[2] + 25)])
        c1 = p0 + d * .25 + up * 1.1; c2 = p0 + d * .75 + up * .55                               # rise steeply, then a flatter approach
        B = lambda w: (1 - w) ** 3 * p0 + 3 * (1 - w) ** 2 * w * c1 + 3 * (1 - w) * w * w * c2 + w ** 3 * p1
        w = ss(u) * .55 + u * .45; p = B(w); q = B(min(1, w + .01)) - p
        hz = lerp(10.5, 8.6, ss(u / .4)); amp = lerp(62, 48, ss(u / .4))
        flap, spread, twist = self._wings(s, hz, amp)
        climb = np.degrees(np.arctan2(q[2], np.hypot(q[0], q[1]) + 1e-6))
        yaw = it['yaw1']; P = dict(pos=tuple(p), yaw=yaw, pitch=12 + .35 * climb + 25 * ss((u - .75) / .25), legs=1 - ss(u / .15) + ss((u - .8) / .2),
                                    spread=spread, flap=flap, twist=twist, sweep=-12 * ss((u - .75) / .25), tail_spread=.35 + .5 * ss((u - .75) / .25), tail_pitch=-10 * ss((u - .75) / .25))
        R = np.radians(yaw); P['feet'] = None; return P

    def _land(self, it, s, u, t):
        p = it['p0']; flap, spread, twist = self._wings(s, 8.6, lerp(50, 20, ss(u)), mid=lerp(20, 50, ss(u / .6)))
        fold = ss((u - .55) / .45); P = self._base(it, p, it['yaw0'], t)
        P.update(pitch=lerp(62, 28, ss(u / .6)), spread=(1 - fold) * spread, flap=(1 - fold) * flap, twist=(1 - fold) * twist, sweep=-15 * (1 - fold),
                 tail_spread=.85 * (1 - fold), tail_pitch=-12 * (1 - fold), crouch=1.2 * np.sin(np.pi * ss(u / .5)))
        return P

    def _settle(self, it, s, u, t):
        P = self._base(it, it['p0'], it['yaw0'], t); P.update(puff=.35 * np.sin(np.pi * u)); return P
