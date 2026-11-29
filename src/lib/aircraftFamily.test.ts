import { expect } from 'chai';
import { isCataloguedType, pickAircraftImageType } from './aircraftFamily';

const HAVE = ['A20N', 'A21N', 'A319', 'A320', 'A333', 'A359', 'A388', 'B38M', 'B738', 'B763', 'B77W', 'B789', 'E190'];

describe('pickAircraftImageType', () => {
	it('uses the own image when there is one', () => {
		expect(pickAircraftImageType(HAVE, 'A320')).to.equal('A320');
	});

	it('maps close relatives', () => {
		expect(
			pickAircraftImageType(
				HAVE.filter(t => t !== 'A321'),
				'A321',
			),
		).to.equal('A320');
		expect(pickAircraftImageType(HAVE, 'B739')).to.equal('B738');
		expect(pickAircraftImageType(HAVE, 'B772')).to.equal('B77W');
		expect(pickAircraftImageType(HAVE, 'A339')).to.equal('A333');
		expect(pickAircraftImageType(HAVE, 'E75L')).to.equal('E190');
	});

	it('falls back to the same first two characters, nearest number first', () => {
		expect(pickAircraftImageType(HAVE, 'A350')).to.equal('A359');
		expect(pickAircraftImageType(HAVE, 'B77X')).to.equal('B77W');
		expect(pickAircraftImageType(['B738', 'B763', 'B789'], 'B77X')).to.equal('B763');
	});

	it('uses the group master and never a foreign model for catalogued types', () => {
		const have = [...HAVE, 'B748'];
		expect(pickAircraftImageType(have, 'B744')).to.equal('B748');
		expect(pickAircraftImageType(have, 'B742')).to.equal('B748');
		expect(pickAircraftImageType(have, 'B712')).to.equal(''); // MD-80 group has no master yet
		expect(pickAircraftImageType(have, 'EC35')).to.equal(''); // helicopter
		expect(pickAircraftImageType(have, 'GLF6')).to.equal(''); // business jet
		expect(isCataloguedType('EC35')).to.equal(true);
		expect(isCataloguedType('ZZZZ')).to.equal(false);
	});

	it('returns nothing for an unrelated type', () => {
		expect(pickAircraftImageType(HAVE, 'C172')).to.equal('');
		expect(pickAircraftImageType([], 'A320')).to.equal('');
	});
});
