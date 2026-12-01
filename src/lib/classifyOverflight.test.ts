import { expect } from 'chai';
import { getMatches } from './classify';
import type { Aircraft, JetFrameConfig } from './types';

describe('overflight classification', () => {
	const config = {
		homeLat: 50.0,
		homeLon: 8.5,
		windowBearingDeg: 90,
		windowFovDeg: 60,
		maxHomeDistanceNm: 10,
		minAltitudeFt: 1000,
		maxAltitudeFt: 5000,
		overflightOnly: false,
		overflightEnabled: true,
		overflightMaxDistanceNm: 1.2,
		overflightMinAltitudeFt: 4000,
		overflightMaxAltitudeFt: 45000,
		overflightRequiresWindow: false,
		autoRunwayTrackToleranceDeg: 65,
		minClimbRate: 60,
		minSinkRate: -60,
		contentLang: 'de',
		airport: { lat: 50.03, lon: 8.57, iata: 'FRA' },
	} as unknown as JetFrameConfig;

	const plane = (over: Partial<Aircraft>): Aircraft =>
		({
			hex: 'abc',
			callsign: 'TST1',
			type: 'A320',
			lat: 50.002,
			lon: 8.505,
			altFt: 12000,
			verticalRate: 0,
			trackDeg: 108,
			...over,
		}) as Aircraft;

	it('a high climbing aircraft over home is an overflight, not a takeoff', () => {
		const res = getMatches(config, [plane({ altFt: 12000, verticalRate: 1500, trackDeg: 220 })]);
		expect(res).to.have.length(1);
		expect(res[0].mode).to.equal('OVERFLIGHT');
	});

	it('a high descending aircraft over home is an overflight, not a landing', () => {
		const res = getMatches(config, [plane({ altFt: 9000, verticalRate: -800, trackDeg: 20 })]);
		expect(res).to.have.length(1);
		expect(res[0].mode).to.equal('OVERFLIGHT');
	});

	it('a low aircraft in the window still counts as takeoff', () => {
		const res = getMatches(config, [
			plane({ lat: 50.0, lon: 8.52, altFt: 2500, verticalRate: 1800, trackDeg: 200 }),
		]);
		expect(res).to.have.length(1);
		expect(res[0].mode).to.equal('TAKEOFF');
	});
});
