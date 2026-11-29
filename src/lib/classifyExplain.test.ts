import { expect } from 'chai';
import { explainRejections } from './classify';
import type { Aircraft, JetFrameConfig } from './types';

describe('explainRejections', () => {
	const config = {
		homeLat: 50.0,
		homeLon: 8.5,
		windowBearingDeg: 90,
		windowFovDeg: 60,
		maxHomeDistanceNm: 10,
		minAltitudeFt: 1000,
		maxAltitudeFt: 5000,
		overflightOnly: false,
		overflightEnabled: false,
		overflightMaxDistanceNm: 5,
		overflightMinAltitudeFt: 1000,
		overflightMaxAltitudeFt: 20000,
		overflightRequiresWindow: false,
		autoRunwayTrackToleranceDeg: 65,
		minClimbRate: 60,
		minSinkRate: -60,
		contentLang: 'de',
		airport: { lat: 50.03, lon: 8.57, iata: 'FRA' },
	} as unknown as JetFrameConfig;

	it('names the reason for an aircraft outside the altitude band', () => {
		const a = {
			hex: 'abc',
			callsign: 'TST1',
			type: 'A320',
			lat: 50.0,
			lon: 8.55,
			altFt: 12000,
			verticalRate: 0,
			trackDeg: 0,
		} as Aircraft;
		const lines = explainRejections(config, [a]);
		expect(lines).to.have.length(1);
		expect(lines[0]).to.include('TST1');
		expect(lines[0]).to.include('altitude 12000 ft outside 1000-5000');
	});

	it('limits the output to the nearest aircraft', () => {
		const list = [1, 2, 3, 4, 5, 6].map(
			i =>
				({
					hex: String(i),
					lat: 50.0 + i * 0.01,
					lon: 8.5,
					altFt: 3000,
					verticalRate: 0,
					trackDeg: 0,
				}) as Aircraft,
		);
		expect(explainRejections(config, list, 3)).to.have.length(3);
	});
});
