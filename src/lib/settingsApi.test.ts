import { expect } from 'chai';
import {
	DEFAULT_SPEECH_TEMPLATE,
	applyPendingAirport,
	buildMapUrl,
	lookupAirport,
	applyPendingHome,
	buildSearchUrl,
	searchAddresses,
	searchAirports,
	setPendingAirport,
	setPendingHome,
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
	{
		iata: 'DUS',
		name: 'Dusseldorf Airport',
		city: 'Dusseldorf',
		city_DE: 'Düsseldorf',
		lat: 51.28,
		lon: 6.76,
		scheduled: true,
		type: 'large_airport',
	},
	{
		iata: 'BHX',
		name: 'Birmingham Airport',
		city: 'Birmingham',
		lat: 52.45,
		lon: -1.74,
		scheduled: true,
		type: 'large_airport',
	},
	{
		iata: 'HAM',
		name: 'Hamburg Airport',
		city: 'Hamburg',
		city_DE: 'Hamburg',
		lat: 53.63,
		lon: 9.99,
		scheduled: true,
		type: 'large_airport',
	},
	{
		iata: 'AKF',
		name: 'Kufra Airport',
		city: 'Kufra-Oasen',
		lat: 24.17,
		lon: 23.31,
		scheduled: true,
		type: 'small_airport',
	},
	{ iata: 'XYZ', name: 'Field', city: 'Nowhere', lat: 1, lon: 2, scheduled: false },
];

describe('settingsApi', () => {
	it('normalizes umlauts', () => {
		expect(normalizeSearchText('München')).to.equal('muenchen');
	});

	it('puts the exact airport code first, then code prefix, city prefix, rest', () => {
		const codes = (q: string): string[] => searchAirports(AIRPORTS, q, 'de').map(h => h.iata);
		expect(codes('fra')[0]).to.equal('FRA');
		expect(codes('FRA')).to.deep.equal(['FRA', 'AKF']);
		expect(codes('dus')[0]).to.equal('DUS');
		expect(codes('ham')[0]).to.equal('HAM');
		expect(codes('ham')).to.include('BHX');
		expect(codes('Düsseldorf')[0]).to.equal('DUS');
		expect(codes('mu')[0]).to.equal('MUC');
		expect(codes('x')).to.deep.equal([]);
		expect(codes('zzzz')).to.deep.equal([]);
		expect(searchAirports(AIRPORTS, 'fra', 'de')[0].label).to.equal('FRA - Frankfurt');
	});

	it('applies the picked airport only once one was picked', () => {
		expect(applyPendingAirport(AIRPORTS, 'de').error).to.equal('Pick an airport first');
		expect(setPendingAirport('x')).to.equal(false);
		expect(setPendingAirport('dus')).to.equal(true);
		expect(applyPendingAirport(AIRPORTS, 'de').native?.airportIata).to.equal('DUS');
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

	it('searches addresses with Photon', async () => {
		const hits = await searchAddresses(() => Promise.resolve(PHOTON), 'Herrnröther str 27', 'de');
		expect(hits[0]).to.deep.equal({
			label: 'Herrnröther Straße 27, 63303 Dreieich, Deutschland',
			lat: 50.017573,
			lon: 8.700459,
		});
		expect(await searchAddresses(() => Promise.reject(new Error('no request')), 'ab', 'de')).to.deep.equal([]);
		const urls: string[] = [];
		const spy = (url: string): Promise<any> => {
			urls.push(decodeURIComponent(url.replace(/\+/g, ' ')));
			return Promise.resolve({ features: [] });
		};
		await searchAddresses(spy, 'Herrnröther str 27', 'de');
		await searchAddresses(spy, 'Hauptstr. 5', 'de');
		expect(urls[0]).to.contain('q=Herrnröther straße 27');
		expect(urls[1]).to.contain('q=Hauptstraße 5');
		await searchAddresses(spy, 'Dreieich', 'de', '50.01', '8.7');
		expect(urls[2]).to.contain('lat=50.01&lon=8.7');
		expect(urls[0]).to.not.contain('lat=');
	});

	it('applies the picked address only once one was picked', () => {
		expect(applyPendingHome().error).to.equal('Pick an address first');
		expect(setPendingHome('x', 8, 'Nowhere')).to.equal(false);
		expect(setPendingHome(95, 8, 'Nowhere')).to.equal(false);
		expect(setPendingHome(50.0175731, 8.700459, 'Dreieich')).to.equal(true);
		expect(applyPendingHome().native).to.deep.equal({
			homeLat: 50.017573,
			homeLon: 8.700459,
			homeSearch: 'Dreieich',
		});
	});

	it('builds the address search URL like the map URL', () => {
		expect(buildSearchUrl({ href: 'http://192.168.1.5:8081/#x', webPort: 8189, lang: 'de' })).to.equal(
			'http://192.168.1.5:8189/settingsSearch.html#lang=de',
		);
		expect(
			buildSearchUrl({ href: 'http://h:8081/', webPort: 8189, lang: 'de', homeLat: 50.1, homeLon: 8.6 }),
		).to.equal('http://h:8189/settingsSearch.html#lang=de&hLat=50.1&hLon=8.6');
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
