import { expect } from 'chai';
import {
	DEFAULT_SPEECH_TEMPLATE,
	buildAirportOptions,
	buildMapUrl,
	lookupAirport,
	lookupHome,
	normalizeSearchText,
} from './settingsApi';

const AIRPORTS = [
	{
		iata: 'FRA',
		icao: 'EDDF',
		name: 'Frankfurt am Main Airport',
		city: 'Frankfurt',
		city_DE: 'Frankfurt',
		lat: 50.033333,
		lon: 8.570556,
		scheduled: true,
	},
	{
		iata: 'MUC',
		icao: 'EDDM',
		name: 'Munich Airport',
		city: 'Munich',
		city_DE: 'München',
		lat: 48.353802,
		lon: 11.7861,
		scheduled: true,
	},
	{ iata: 'XYZ', name: 'Field', city: 'Nowhere', lat: 1, lon: 2, scheduled: false },
];

describe('settingsApi', () => {
	it('normalizes umlauts', () => {
		expect(normalizeSearchText('München')).to.equal('muenchen');
	});

	it('lists only airports with scheduled service', () => {
		const list = buildAirportOptions(AIRPORTS, 'de');
		expect(list.map(o => o.value)).to.deep.equal(['FRA', 'MUC']);
		expect(list[1].label).to.equal('MUC - München (Munich Airport)');
		expect(buildAirportOptions(AIRPORTS, 'en')[1].label).to.equal('MUC - Munich');
	});

	it('finds airports by code and by city name', () => {
		expect(lookupAirport(AIRPORTS, 'fra', 'de').native?.airportIata).to.equal('FRA');
		const m = lookupAirport(AIRPORTS, 'münchen', 'de').native;
		expect(m?.airportIata).to.equal('MUC');
		expect(m?.airportName).to.equal('München');
		expect(m?.airportLat).to.equal(48.353802);
		expect(lookupAirport(AIRPORTS, 'zzz', 'de').error).to.equal('No airport found');
		expect(lookupAirport(AIRPORTS, '', 'de').error).to.be.a('string');
	});

	it('geocodes the home address', async () => {
		const ok = await lookupHome(() => Promise.resolve([{ lat: '50.0863712', lon: '8.6916301' }]), 'Frankfurt');
		expect(ok.native).to.deep.equal({ homeLat: 50.086371, homeLon: 8.69163 });
		expect((await lookupHome(() => Promise.resolve([]), 'x')).error).to.equal('Address not found');
		expect((await lookupHome(() => Promise.reject(new Error('net')), 'x')).error).to.equal('Address search failed');
	});

	it('default speech text matches io-package', () => {
		// eslint-disable-next-line @typescript-eslint/no-require-imports
		const io = require('../../io-package.json');
		expect(DEFAULT_SPEECH_TEMPLATE).to.equal(io.native.speechTemplate);
	});

	it('builds the map URL from the admin address', () => {
		const url = buildMapUrl({
			href: 'http://192.168.1.5:8081/#tab-instances/config/system.adapter.jetframe.0',
			webPort: 8189,
			homeLat: 50.1,
			homeLon: 8.7,
			overflightEnabled: true,
			lang: 'de',
		});
		expect(url.startsWith('http://192.168.1.5:8189/settingsMap.html#')).to.equal(true);
		expect(url).to.contain('hLat=50.1');
		expect(url).to.contain('ovf=1');
		expect(buildMapUrl({ href: 'nonsense' })).to.contain('localhost:8189');
	});
});
