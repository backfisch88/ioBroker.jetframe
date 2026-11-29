import { expect } from 'chai';
import { enrichFlightInfo } from './flightInfo';
import { StandingData, setStandingData } from './standingData';
import type { AdapterLike, Aircraft, JetFrameConfig } from './types';

const ROUTES = `Callsign,Code,Number,AirlineCode,AirportCodes
DLH7CM,DLH,7CM,DLH,EDDN-EDDF
DLH400,DLH,400,DLH,EDDF-KJFK
`;
const AIRPORTS = `Code,Name,ICAO,IATA,Location,CountryISO2,Latitude,Longitude,AltitudeFeet
EDDF,Frankfurt-am-Main International Airport,EDDF,FRA,Frankfurt-am-Main,DE,50.026402,8.543130,364
EDDN,Nürnberg Airport,EDDN,NUE,Nürnberg,DE,49.498699,11.066900,1046
KJFK,John F Kennedy International Airport,KJFK,JFK,New York,US,40.639801,-73.778900,13
`;
const AIRLINES = `Code,Name,ICAO,IATA,PositioningFlightPattern,CharterFlightPattern
DLH,Lufthansa,DLH,LH,,
`;

const config = {
	contentLang: 'en',
	airport: { iata: 'FRA', icao: 'EDDF', name: 'Frankfurt' },
} as unknown as JetFrameConfig;

const adapter = {
	namespace: 'jetframe.0',
	getForeignStateAsync: () => Promise.resolve(null),
} as unknown as AdapterLike;

function aircraft(callsign: string, mode: Aircraft['mode']): Aircraft {
	return { hex: '3c674f', callsign, type: 'A320', registration: 'D-AIZO', mode } as Aircraft;
}

describe('enrichFlightInfo with standing data', () => {
	let calls: string[] = [];
	const httpJson = (url: string): Promise<any> => {
		calls.push(url);
		return Promise.reject(new Error('offline'));
	};
	const httpText = (url: string): Promise<string> => {
		calls.push(url);
		return Promise.reject(new Error('offline'));
	};
	const noLog = (): void => undefined;

	beforeEach(() => {
		calls = [];
		const sd = new StandingData();
		sd.loadAirlines(AIRLINES);
		sd.loadAirports(AIRPORTS);
		sd.loadRoutes(ROUTES);
		setStandingData(sd);
	});
	afterEach(() => setStandingData(null));

	it('takes route and airline from the standing data without asking route sources online', async () => {
		const res = await enrichFlightInfo(
			adapter,
			config,
			aircraft('DLH7CM', 'LANDING'),
			httpJson,
			httpText,
			noLog,
			noLog,
		);
		expect(res.originIata).to.equal('NUE');
		expect(res.destIata).to.equal('FRA');
		expect(res.routeText).to.equal('NUE → FRA');
		expect(res.routeSource).to.equal('standing-data+airportjson');
		expect(res.airlineName).to.equal('Lufthansa');
		// with route and airline known locally only the owner lookup (hex) goes online, no route source
		expect(calls).to.deep.equal(['https://hexdb.io/hex-airline?hex=3c674f']);
	});

	it('falls back to the online sources when the route contradicts the flight mode', async () => {
		const res = await enrichFlightInfo(
			adapter,
			config,
			aircraft('DLH400', 'LANDING'),
			httpJson,
			httpText,
			noLog,
			noLog,
		);
		expect(res.routeSource).to.not.equal('standing-data+airportjson');
		expect(calls.some(u => /adsbdb/.test(u))).to.equal(true);
		expect(calls.some(u => /hexdb/.test(u))).to.equal(true);
	});
});
