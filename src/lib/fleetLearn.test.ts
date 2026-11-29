import { expect } from 'chai';
import { FleetLearn, LEARN_MIN_REGS_CLOSED } from './fleetLearn';

const INDEX = {
	airlines: { DLH: {}, UAE: {}, XYZ: {} },
	fleet: { DLH: ['A320', 'A321'], UAE: ['A388', 'B77W'] },
	fleetClosed: ['UAE'],
};
const T0 = Date.parse('2026-11-26T12:00:00Z');
const DAY = 86400000;

describe('FleetLearn', () => {
	it('needs two different registrations before an unknown type is added', () => {
		const f = new FleetLearn(INDEX);
		expect(f.record('DLH', 'A359', 'D-AIXA', T0)).to.equal(false);
		expect(f.record('DLH', 'A359', 'D-AIXA', T0 + 1000)).to.equal(false); // same registration again
		expect(f.overlay(T0 + 2000).airlines).to.deep.equal({});
		expect(f.record('DLH', 'A359', 'D-AIXB', T0 + 3000)).to.equal(true);
		expect(f.overlay(T0 + 4000).airlines).to.deep.equal({ DLH: ['A359'] });
	});

	it('hands the IATA code of the operator to the web UI', () => {
		const f = new FleetLearn(INDEX);
		f.record('DLH', 'A359', 'D-AIXA', T0, 'LH');
		f.record('DLH', 'A359', 'D-AIXB', T0, 'LH');
		expect(f.overlay(T0).aliases).to.deep.equal({ DLH: ['LH'] });
	});

	it('ignores types the library already knows, unknown operators and bad values', () => {
		const f = new FleetLearn(INDEX);
		expect(f.record('DLH', 'A320', 'D-AAAA', T0)).to.equal(false);
		expect(f.record('QQQ', 'A359', 'D-AAAA', T0)).to.equal(false);
		expect(f.record('DLH', '', 'D-AAAA', T0)).to.equal(false);
		expect(f.record('DLH', 'A359', '', T0)).to.equal(false);
		expect(f.record('DLH', 'A359', 'x', T0)).to.equal(false);
		expect(f.overlay(T0).learned).to.have.length(0);
	});

	it('is stricter for closed fleets', () => {
		const f = new FleetLearn(INDEX);
		f.record('UAE', 'A319', 'A6-AAA', T0);
		f.record('UAE', 'A319', 'A6-AAB', T0);
		expect(f.overlay(T0).airlines).to.deep.equal({});
		expect(f.record('UAE', 'A319', 'A6-AAC', T0)).to.equal(true);
		const o = f.overlay(T0);
		expect(o.airlines.UAE).to.deep.equal(['A319']);
		expect(o.learned[0].closed).to.equal(true);
		expect(o.learned[0].regs).to.equal(LEARN_MIN_REGS_CLOSED);
	});

	it('forgets registrations older than the window and survives save and load', () => {
		const f = new FleetLearn(INDEX);
		f.record('DLH', 'A359', 'D-AIXA', T0);
		f.record('DLH', 'A359', 'D-AIXB', T0 + DAY);
		const g = new FleetLearn(INDEX);
		g.load(JSON.parse(JSON.stringify(f.toJSON())), T0 + 2 * DAY);
		expect(g.overlay(T0 + 2 * DAY).airlines.DLH).to.deep.equal(['A359']);
		expect(g.overlay(T0 + 100 * DAY).airlines).to.deep.equal({});
	});
});
