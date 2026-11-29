import { expect } from 'chai';
import { cityOnly } from './states';

describe('cityOnly', () => {
	it('drops airport words and leftover separators', () => {
		expect(cityOnly('Dallas/Fort Worth International Airport')).to.equal('Dallas');
		expect(cityOnly('Dallas-Fort Worth')).to.equal('Dallas');
		expect(cityOnly('Frankfurt am Main Airport')).to.equal('Frankfurt');
		expect(cityOnly('Mumbai (ehemals Bombay)')).to.equal('Mumbai');
		expect(cityOnly('Houston George Bush Intercontinental Airport')).to.equal(
			'Houston George Bush Intercontinental',
		);
	});
});
