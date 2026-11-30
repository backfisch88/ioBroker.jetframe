import { expect } from 'chai';
import {
	DEFAULT_SPEECH_TEMPLATE,
	buildMapUrl,
	lookupAirport,
	lookupHome,
	normalizeSearchText,
	suggestAddresses,
	suggestAirports,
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

	it('suggests airports best match first and only for typed text', () => {
		expect(suggestAirports(AIRPORTS, '', 'de')).to.deep.equal([]);
		expect(suggestAirports(AIRPORTS, 'f', 'de')).to.deep.equal([]);
		const fra = suggestAirports(AIRPORTS, 'fra', 'de');
		expect(fra.map(o => o.value)).to.deep.equal(['FRA']);
		expect(suggestAirports(AIRPORTS, 'mün', 'de')[0].label).to.equal('MUC - München (Munich Airport)');
		expect(suggestAirports(AIRPORTS, 'munich', 'en').map(o => o.value)).to.deep.equal(['MUC']);
		// not scheduled airports are left out
		expect(suggestAirports(AIRPORTS, 'xyz', 'de')).to.deep.equal([]);
		// exact code before partial matches
		const many = [
			{ iata: 'AAA', name: 'Franz Field', city: 'Franz', scheduled: true },
			{ iata: 'FRA', name: 'Frankfurt', city: 'Frankfurt', scheduled: true },
		];
		expect(suggestAirports(many, 'fra', 'en').map(o => o.value)).to.deep.equal(['FRA', 'AAA']);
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

	const PHOTON = {
		features: [
			{
				geometry: { coordinates: [8.700459, 50.017573] },
				properties: {
					street: 'Herrnröther Straße',
					housenumber: '27',
					postcode: '63303',
					city: 'Dreieich',
					country: 'Deutschland',
				},
			},
			{ geometry: { coordinates: [8.7, 50.0] }, properties: { name: 'Dreieich', country: 'Deutschland' } },
		],
	};

	it('suggests addresses whose value starts with the typed text', async () => {
		const opts = await suggestAddresses(() => Promise.resolve(PHOTON), 'Herrnröther str 27', 'de');
		expect(opts[0].label).to.equal('Herrnröther Straße 27, 63303 Dreieich, Deutschland');
		expect(opts[0].value.toLowerCase()).to.contain('herrnröther str 27');
		expect(opts[1].label).to.equal('Dreieich, Deutschland');
		expect(await suggestAddresses(() => Promise.resolve(PHOTON), 'ab', 'de')).to.deep.equal([]);
		expect(await suggestAddresses(() => Promise.reject(new Error('net')), 'Dreieich', 'de')).to.deep.equal([]);
		// a picked suggestion is answered from the cache
		const again = await suggestAddresses(() => Promise.reject(new Error('net')), opts[0].value, 'de');
		expect(again).to.deep.equal([{ label: opts[0].label, value: opts[0].value }]);
	});

	it('sets the home coordinates from a picked suggestion or a free address', async () => {
		const opts = await suggestAddresses(() => Promise.resolve(PHOTON), 'Herrnröther str 27', 'de');
		const noNet = (): Promise<any> => Promise.reject(new Error('no request expected'));
		const picked = await lookupHome(noNet, opts[0].value, 'de');
		expect(picked.native).to.deep.equal({
			homeLat: 50.017573,
			homeLon: 8.700459,
			homeSearch: 'Herrnröther Straße 27, 63303 Dreieich, Deutschland',
		});
		const free = await lookupHome(() => Promise.resolve(PHOTON), 'Dreieich Herrnröther 27', 'de');
		expect(free.native?.homeLat).to.equal(50.017573);
	});

	it('falls back to Nominatim and reports errors', async () => {
		const nominatim = (url: string): Promise<any> =>
			url.includes('photon')
				? Promise.resolve({ features: [] })
				: Promise.resolve([{ lat: '50.1', lon: '8.7', display_name: 'Somewhere' }]);
		expect((await lookupHome(nominatim, 'zz fallback test', 'de')).native).to.deep.equal({
			homeLat: 50.1,
			homeLon: 8.7,
			homeSearch: 'Somewhere',
		});
		const empty = (url: string): Promise<any> => Promise.resolve(url.includes('photon') ? { features: [] } : []);
		expect((await lookupHome(empty, 'qq nothing', 'de')).error).to.equal('Address not found');
		expect((await lookupHome(() => Promise.reject(new Error('net')), 'x1 x2 x3', 'de')).error).to.equal(
			'Address search failed',
		);
		expect((await lookupHome(empty, '', 'de')).error).to.equal('Please enter an address');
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
