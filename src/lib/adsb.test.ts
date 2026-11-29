import { expect } from 'chai';
import { fetchAdsb, parseAircraft, resetAdsbSourceHealth } from './adsb';
import type { JetFrameConfig } from './types';

const config = { homeLat: 50.0267, homeLon: 8.5583, radiusNm: 15 } as unknown as JetFrameConfig;

const OK_BODY = { ac: [{ hex: '3c674f', flight: 'DLH7CM  ', lat: 49.95, lon: 8.22, alt_baro: 3800, seen: 0.1 }] };

/**
 * Creates a fake HTTP helper. `answers` maps a host fragment to a function
 * that returns a body or throws.
 *
 * @param answers per-host behaviour
 */
function fakeHttp(answers: Record<string, () => unknown>): { fn: (url: string) => Promise<unknown>; calls: string[] } {
	const calls: string[] = [];
	return {
		calls,
		fn: (url: string) => {
			calls.push(url);
			try {
				for (const [host, answer] of Object.entries(answers)) {
					if (url.includes(host)) {
						return Promise.resolve(answer());
					}
				}
				return Promise.reject(new Error(`unexpected url ${url}`));
			} catch (e) {
				return Promise.reject(e instanceof Error ? e : new Error(String(e)));
			}
		},
	};
}

const noDelay = (): Promise<void> => Promise.resolve();

describe('fetchAdsb', () => {
	beforeEach(() => resetAdsbSourceHealth());

	it('uses adsb.fi first when it works', async () => {
		const http = fakeHttp({ 'adsb.fi': () => OK_BODY });
		const res = await fetchAdsb(config, http.fn, noDelay);
		expect(res.aircraft).to.have.length(1);
		expect(http.calls).to.have.length(1);
		expect(http.calls[0]).to.include('opendata.adsb.fi');
	});

	it('falls back to adsb.lol on HTTP 429 of adsb.fi and does not ask adsb.fi again while paused', async () => {
		let now = 1_000_000;
		const http = fakeHttp({
			'adsb.fi': () => {
				throw new Error('HTTP 429 at x');
			},
			'adsb.lol': () => OK_BODY,
		});

		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		expect(http.calls.filter(u => u.includes('adsb.fi'))).to.have.length(1);

		now += 20_000;
		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		expect(http.calls.filter(u => u.includes('adsb.fi'))).to.have.length(1);
		expect(http.calls.filter(u => u.includes('adsb.lol'))).to.have.length(3);
	});

	it('asks adsb.fi again after the pause has ended and resets on success', async () => {
		let now = 1_000_000;
		let fiWorks = false;
		const http = fakeHttp({
			'adsb.fi': () => {
				if (!fiWorks) {
					throw new Error('HTTP 429 at x');
				}
				return OK_BODY;
			},
			'adsb.lol': () => OK_BODY,
		});

		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		now += 5 * 60 * 1000 + 1;
		fiWorks = true;
		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		expect(http.calls.filter(u => u.includes('adsb.fi'))).to.have.length(3);
	});

	it('backs off further after repeated 429 (second pause is 10 minutes)', async () => {
		let now = 1_000_000;
		const http = fakeHttp({
			'adsb.fi': () => {
				throw new Error('HTTP 429 at x');
			},
			'adsb.lol': () => OK_BODY,
		});

		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		now += 5 * 60 * 1000 + 1;
		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		now += 5 * 60 * 1000 + 1;
		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		expect(http.calls.filter(u => u.includes('adsb.fi'))).to.have.length(2);
	});

	it('still tries the source whose pause ends first when all sources are paused', async () => {
		const now = 1_000_000;
		const http = fakeHttp({
			'adsb.fi': () => {
				throw new Error('HTTP 429 at x');
			},
			'adsb.lol': () => {
				throw new Error('HTTP 500 at x');
			},
			'airplanes.live': () => {
				throw new Error('HTTP 500 at x');
			},
		});

		const first = await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		expect(first.aircraft).to.have.length(0);

		http.calls.length = 0;
		await fetchAdsb(config, http.fn, noDelay, undefined, () => now);
		const hosts = new Set(http.calls.map(u => new URL(u).host));
		expect(hosts.size).to.equal(1);
		expect(hosts.has('opendata.adsb.fi')).to.equal(false);
	});

	it('falls back to airplanes.live when adsb.fi and adsb.lol fail', async () => {
		const http = fakeHttp({
			'adsb.fi': () => {
				throw new Error('HTTP 429 at x');
			},
			'adsb.lol': () => {
				throw new Error('HTTP 503 at x');
			},
			'airplanes.live': () => OK_BODY,
		});
		const res = await fetchAdsb(config, http.fn, noDelay);
		expect(res.aircraft).to.have.length(1);
		expect(http.calls[http.calls.length - 1]).to.match(/api\.airplanes\.live\/v2\/point\/.+\/15$/);
	});
});

describe('parseAircraft', () => {
	it('parses a real adsb.fi aircraft (trims callsign, keeps registration and type)', () => {
		const list = parseAircraft({
			ac: [
				{
					hex: '3c4a21',
					flight: 'DLH705  ',
					r: 'D-ABQA',
					t: 'B789',
					alt_baro: 2625,
					gs: 166.4,
					track: 69.61,
					baro_rate: -640,
					squawk: '3226',
					lat: 49.985779,
					lon: 8.360234,
					seen: 0.1,
					seen_pos: 0.15,
				},
			],
		});
		expect(list).to.have.length(1);
		expect(list[0]).to.include({ callsign: 'DLH705', registration: 'D-ABQA', type: 'B789', altFt: 2625 });
	});

	it('treats alt_baro "ground" as 0 ft', () => {
		const list = parseAircraft({
			ac: [{ hex: '3c4acd', flight: 'DLH781 ', alt_baro: 'ground', lat: 50.04, lon: 8.57, seen: 1.3 }],
		});
		expect(list[0].altFt).to.equal(0);
	});

	it('drops aircraft without a recent position', () => {
		const list = parseAircraft({ ac: [{ hex: 'aaaaaa', lat: 50, lon: 8, seen: 120 }] });
		expect(list).to.have.length(0);
	});
});
