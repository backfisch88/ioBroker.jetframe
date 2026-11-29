/* global document, location */
/* Sky behind the pages (home, statistics, heatmap, gallery): colour from the sun's height at home and from the real weather, like the live display.
   Sets --pg-top / --pg-mid / --pg-bot / --pg-glow on <html>. ?sky=clear|dusk|night|overcast|rain|snow|fog|nightrain|storm previews a situation. */
(() => {
	'use strict';
	const PAL = [
		[-12, [10, 18, 48], [20, 34, 74], [34, 54, 96]],
		[-6, [31, 47, 94], [90, 90, 134], [208, 138, 124]],
		[0, [63, 95, 156], [217, 154, 134], [244, 199, 154]],
		[6, [79, 134, 200], [157, 187, 224], [241, 220, 192]],
		[15, [93, 152, 214], [141, 187, 230], [207, 227, 245]],
	];
	const PRESETS = {
		clear: { e: 38, w: { cloud: 4, code: 0 } },
		dusk: { e: -1, w: { cloud: 35, code: 2 } },
		night: { e: -30, w: { cloud: 12, code: 1 } },
		overcast: { e: 30, w: { cloud: 100, code: 3 } },
		rain: { e: 30, w: { cloud: 100, code: 63, precip: 2.5 } },
		snow: { e: 20, w: { cloud: 100, code: 73, precip: 0.8 } },
		fog: { e: 25, w: { cloud: 100, code: 45, visibility: 300 } },
		nightrain: { e: -30, w: { cloud: 100, code: 63, precip: 2.5 } },
		storm: { e: 25, w: { cloud: 100, code: 95, precip: 6 } },
	};
	const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
	const smooth = (e0, e1, x) => {
		const t = clamp((x - e0) / (e1 - e0), 0, 1);
		return t * t * (3 - 2 * t);
	};
	let lat = null,
		lon = null,
		wx = null,
		force = null;

	function sunElevation(la, lo, date) {
		const rad = Math.PI / 180;
		const d = date.getTime() / 86400000 + 2440587.5 - 2451545.0;
		const L = (280.46 + 0.9856474 * d) % 360;
		const g = ((357.528 + 0.9856003 * d) % 360) * rad;
		const lam = (L + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * rad;
		const eps = (23.439 - 4e-7 * d) * rad;
		const dec = Math.asin(Math.sin(eps) * Math.sin(lam));
		const ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam));
		const H = (((280.46061837 + 360.98564736629 * d) % 360) + lo) * rad - ra;
		return Math.asin(Math.sin(la * rad) * Math.sin(dec) + Math.cos(la * rad) * Math.cos(dec) * Math.cos(H)) / rad;
	}

	function colours(e) {
		if (e <= PAL[0][0]) {
			return [PAL[0][1], PAL[0][2], PAL[0][3]];
		}
		const l = PAL[PAL.length - 1];
		if (e >= l[0]) {
			return [l[1], l[2], l[3]];
		}
		let i = 0;
		while (e > PAL[i + 1][0]) {
			i++;
		}
		const t = (e - PAL[i][0]) / (PAL[i + 1][0] - PAL[i][0]);
		return [1, 2, 3].map(k => PAL[i][k].map((v, c) => v + (PAL[i + 1][k][c] - v) * t));
	}

	function params(e, w) {
		const c = clamp((w.cloud || 0) / 100, 0, 1),
			code = w.code || 0,
			precip = w.precip || 0;
		const snow = (code >= 71 && code <= 77) || code === 85 || code === 86;
		const thunder = code >= 95;
		const rainy = !snow && ((code >= 51 && code <= 67) || (code >= 80 && code <= 82) || thunder || precip > 0.1);
		const rain = rainy ? clamp((code >= 61 || thunder ? 0.45 : 0.25) + precip / 5, 0.2, 1) : 0;
		const snowy = snow ? clamp(0.45 + precip / 2, 0.4, 1) : 0;
		const vis = w.visibility == null ? 24000 : w.visibility;
		const fog = code === 45 || code === 48 ? 0.6 : clamp((3000 - vis) / 3000, 0, 0.5);
		const day = smooth(-8, 8, e);
		return {
			day,
			grey: clamp(c * 0.72 + rain * 0.3 + snowy * 0.25 + fog * 0.5, 0, 0.88),
			dark: rain * 0.16 + (thunder ? 0.28 : 0) + (c > 0.85 ? 0.06 : 0),
			fog,
		};
	}

	function apply(top, mid, bot, glow) {
		const r = document.documentElement.style;
		r.setProperty('--pg-top', top);
		r.setProperty('--pg-mid', mid);
		r.setProperty('--pg-bot', bot);
		r.setProperty('--pg-glow', glow);
		const lum = c => {
			const v = String(c).match(/\d+/g) || [255, 255, 255];
			return 0.3 * v[0] + 0.59 * v[1] + 0.11 * v[2];
		};
		document.documentElement.classList.toggle('pgDark', (lum(top) + lum(bot)) / 2 < 120); // dark sky: loose text outside the cards turns light
		const old = document.querySelector('meta[name="theme-color"]'),
			mt = document.createElement('meta');
		mt.name = 'theme-color';
		mt.content = top;
		if (old) {
			old.replaceWith(mt);
		} else if (document.head) {
			document.head.appendChild(mt);
		}
	}

	function update() {
		if (lat === null && !force) {
			return;
		}
		const e = force ? force.e : sunElevation(lat, lon, new Date());
		const w = force ? force.w : wx || { cloud: 0, code: 0 };
		const k = params(e, w);
		const grade = rgb => {
			const lum = 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2];
			const tgt = [lum * 0.97 + 8 * k.day, lum + 9 * k.day, lum * 1.05 + 12 * k.day];
			return rgb.map((v, i) => Math.round(clamp((v + (tgt[i] - v) * k.grey) * (1 - k.dark), 0, 255)));
		};
		const [t, m, b] = colours(e).map(grade);
		const fg = k.fog * 0.55 * 0.75;
		const top = t.map((v, i) => Math.round(v + ([222, 228, 234][i] - v) * fg));
		const css = a => `rgb(${a.join(',')})`;
		const glow = (0.15 + 0.6 * k.day * (1 - 0.5 * k.grey)).toFixed(2);
		apply(css(top), css(m), css(b), glow);
		try {
			localStorage.setItem('jfPageSky', [css(top), css(m), css(b), glow].join('|'));
		} catch {
			/* ignore */
		}
	}

	try {
		const v = (localStorage.getItem('jfPageSky') || '').split('|');
		if (v.length === 4) {
			apply(v[0], v[1], v[2], v[3]);
		} // last colours at once, no blue flash on load
	} catch {
		/* ignore */
	}

	const q = new URLSearchParams(location.search).get('sky');
	if (q && PRESETS[q]) {
		force = PRESETS[q];
		update();
	}

	async function weather() {
		try {
			const r = await fetch('/sky', { cache: 'no-store' });
			if (r.ok) {
				const j = await r.json();
				wx = j && typeof j.cloud === 'number' ? j : null;
			}
		} catch {
			/* ignore */
		}
		update();
	}

	(async () => {
		if (force) {
			return;
		}
		try {
			const r = await fetch('/config', { cache: 'no-store' });
			if (!r.ok) {
				return;
			}
			const cfg = await r.json();
			lat = Number(cfg.homeLat);
			lon = Number(cfg.homeLon);
			if (!isFinite(lat) || !isFinite(lon)) {
				lat = null;
				return;
			}
		} catch {
			return;
		}
		update();
		weather();
		setInterval(weather, 10 * 60 * 1000);
		setInterval(update, 60 * 1000);
	})();
})();
