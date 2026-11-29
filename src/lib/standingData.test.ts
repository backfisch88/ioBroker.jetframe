import { expect } from 'chai';
import { StandingData, createStandingDataLoader, getStandingData, parseCsvLine, setStandingData } from './standingData';
import type { AdapterLike } from './types';

// Small excerpts of the real standing data (https://github.com/vradarserver/standing-data, CC0).
const ROUTES = `Callsign,Code,Number,AirlineCode,AirportCodes
DLH0TT,DLH,0TT,DLH,LPFR-EDDM
DLH1302,DLH,1302,DLH,EDDF-LCLK-OLBA
DLH1481,DLH,1481,DLH,UDYZ-EDDF
DLH400,DLH,400,DLH,EDDF-KJFK
DLH705,DLH,705,DLH,VRMM-EDDF
DLH781,DLH,781,DLH,WSSS-EDDF
DLH7CM,DLH,7CM,DLH,EDDN-EDDF
EZY1,EZY,1,EZY,EHAM-EGKK
GEC8291,GEC,8291,GEC,HECA-EDDF
HVN31,HVN,31,HVN,VVTS-EDDF
KLC86M,KLC,86M,KLC,LFSB-EHAM
`;

const AIRPORTS = `Code,Name,ICAO,IATA,Location,CountryISO2,Latitude,Longitude,AltitudeFeet
EDDF,Frankfurt-am-Main International Airport,EDDF,FRA,Frankfurt-am-Main,DE,50.026402,8.543130,364
EDDN,Nürnberg Airport,EDDN,NUE,Nürnberg,DE,49.498699,11.066900,1046
EHAM,Amsterdam Airport Schiphol,EHAM,AMS,Amsterdam,NL,52.308601,4.763890,-11
HECA,Cairo International Airport,HECA,CAI,Cairo,EG,30.121901,31.405600,382
KJFK,John F Kennedy International Airport,KJFK,JFK,New York,US,40.639801,-73.778900,13
LCLK,Larnaca International Airport,LCLK,LCA,Larnarca,CY,34.875099,33.624901,8
LFSB,EuroAirport Basel-Mulhouse-Freiburg Airport,LFSB,EAP,Saint-Louis,FR,47.589600,7.529910,885
OLBA,Beirut Rafic Hariri International Airport,OLBA,BEY,Beirut,LB,33.820900,35.488400,87
UDYZ,Zvartnots International Airport,UDYZ,EVN,Yerevan,AM,40.147301,44.395901,2838
VRMM,Malé International Airport,VRMM,MLE,Malé,MV,4.191830,73.529099,6
VVTS,Tan Son Nhat International Airport,VVTS,SGN,Ho Chi Minh City,VN,10.818800,106.652000,33
WSSS,Singapore Changi International Airport,WSSS,SIN,Singapore,SG,1.350190,103.994003,22
LPFR,Faro Airport,LPFR,,Faro,PT,37.014400,-7.965910,24
`;

const AIRLINES = String.raw`Code,Name,ICAO,IATA,PositioningFlightPattern,CharterFlightPattern
DLH,Lufthansa,DLH,LH,,^((987\d)|(99\d\d))$
EZY,easyJet,EZY,U2,9\d\d\d,
GEC,Lufthansa Cargo,GEC,LH,,
HVN,Vietnam Airlines,HVN,VN,,
KLC,KLM Cityhopper,KLC,WA,,
`;

const FRA = { iata: 'FRA', icao: 'EDDF' };

function loaded(): StandingData {
	const sd = new StandingData();
	sd.loadAirlines(AIRLINES);
	sd.loadAirports(AIRPORTS);
	sd.loadRoutes(ROUTES);
	return sd;
}

describe('parseCsvLine', () => {
	it('splits plain and quoted fields', () => {
		expect(parseCsvLine('a,b,,d')).to.deep.equal(['a', 'b', '', 'd']);
		expect(parseCsvLine('a,"b,c",d')).to.deep.equal(['a', 'b,c', 'd']);
		expect(parseCsvLine('x,"say ""hi"""')).to.deep.equal(['x', 'say "hi"']);
	});
});

describe('StandingData', () => {
	it('loads the tables', () => {
		const sd = loaded();
		expect(sd.routes).to.equal(11);
		expect(sd.airlineCount).to.equal(5);
		// airports without an IATA code are skipped
		expect(sd.airportCount).to.equal(12);
	});

	it('normalizes callsigns like the standing-data tools', () => {
		const sd = loaded();
		const key = (cs: string): string | undefined => sd.normalizeCallsign(cs)?.key;
		expect(key('EZY1200')).to.equal('EZY1200');
		expect(key('EZY0001')).to.equal('EZY1');
		expect(key('EZY0000')).to.equal('EZY0');
		expect(key('EZY00AB')).to.equal('EZY0AB');
		expect(key('U21234')).to.equal('EZY1234');
		expect(key('LH400')).to.equal('DLH400');
		expect(key('DLH0TT')).to.equal('DLH0TT');
		expect(key(' dlh7cm ')).to.equal('DLH7CM');
		expect(key('D-ABCD')).to.equal(undefined);
		expect(key('DLH12345')).to.equal(undefined);
		expect(key('')).to.equal(undefined);
	});

	it('finds the airline of a callsign', () => {
		const sd = loaded();
		expect(sd.airlineForCallsign('GEC8291')?.name).to.equal('Lufthansa Cargo');
		expect(sd.airlineForCallsign('KLC86M')?.name).to.equal('KLM Cityhopper');
		expect(sd.airlineForCallsign('LH400')?.name).to.equal('Lufthansa');
		expect(sd.airlineForCallsign('XXX123')).to.equal(null);
	});

	it('resolves the real flights seen at Frankfurt (landing)', () => {
		const sd = loaded();
		const expected: Array<[string, string, string]> = [
			['DLH7CM', 'NUE', 'FRA'],
			['DLH705', 'MLE', 'FRA'],
			['GEC8291', 'CAI', 'FRA'],
			['DLH1481', 'EVN', 'FRA'],
			['DLH781', 'SIN', 'FRA'],
			['HVN31', 'SGN', 'FRA'],
		];
		for (const [cs, from, to] of expected) {
			const r = sd.routeFor(cs, 'LANDING', FRA);
			expect(r.route?.originIata, cs).to.equal(from);
			expect(r.route?.destIata, cs).to.equal(to);
		}
	});

	it('uses first and last stop for an overflight', () => {
		const sd = loaded();
		const r = sd.routeFor('KLC86M', 'OVERFLIGHT', FRA);
		expect(r.route?.originIata).to.equal('EAP');
		expect(r.route?.destIata).to.equal('AMS');
	});

	it('rejects a route that contradicts the flight mode', () => {
		const sd = loaded();
		// DLH400 flies FRA -> JFK, so it cannot be landing at Frankfurt
		expect(sd.routeFor('DLH400', 'LANDING', FRA)).to.deep.equal({ reason: 'mode-conflict' });
		expect(sd.routeFor('DLH400', 'TAKEOFF', FRA).route?.destIata).to.equal('JFK');
		// DLH705 flies to Frankfurt, so it cannot be departing from there
		expect(sd.routeFor('DLH705', 'TAKEOFF', FRA).reason).to.equal('mode-conflict');
	});

	it('picks the right leg of a multi-stop route', () => {
		const sd = loaded();
		const dep = sd.routeFor('DLH1302', 'TAKEOFF', FRA);
		expect(dep.route?.originIata).to.equal('FRA');
		expect(dep.route?.destIata).to.equal('LCA');
		expect(sd.routeFor('DLH1302', 'LANDING', FRA).reason).to.equal('mode-conflict');
	});

	it('works with the IATA code only when the home ICAO is not configured', () => {
		const sd = loaded();
		expect(sd.routeFor('DLH7CM', 'LANDING', { iata: 'FRA' }).route?.originIata).to.equal('NUE');
	});

	it('reports missing routes and unknown airports', () => {
		const sd = loaded();
		expect(sd.routeFor('DLH9999', 'LANDING', FRA).reason).to.equal('no-route');
		expect(sd.routeFor('D-ABCD', '', FRA).reason).to.equal('no-callsign');
		// EGKK is not in the airport table
		expect(sd.routeFor('EZY1', 'OVERFLIGHT', FRA).reason).to.equal('unknown-airport');
		// LPFR has no IATA code
		expect(sd.routeFor('DLH0TT', 'OVERFLIGHT', FRA).reason).to.equal('unknown-airport');
	});
});

describe('createStandingDataLoader', () => {
	function fakeAdapter(): { adapter: AdapterLike; files: Map<string, Buffer> } {
		const files = new Map<string, Buffer>();
		const adapter = {
			readFileAsync: (_ns: string, path: string) => {
				const f = files.get(path);
				return f
					? Promise.resolve({ file: f, mimeType: 'application/octet-stream' })
					: Promise.reject(new Error('not found'));
			},
			writeFileAsync: (_ns: string, path: string, data: Buffer | string) => {
				files.set(path, Buffer.isBuffer(data) ? data : Buffer.from(data));
				return Promise.resolve();
			},
		} as unknown as AdapterLike;
		return { adapter, files };
	}

	const serve = (url: string): Promise<Buffer> => {
		if (url.endsWith('routes.csv')) {
			return Promise.resolve(Buffer.from(ROUTES));
		}
		if (url.endsWith('airports.csv')) {
			return Promise.resolve(Buffer.from(AIRPORTS));
		}
		if (url.endsWith('airlines.csv')) {
			return Promise.resolve(Buffer.from(AIRLINES));
		}
		return Promise.reject(new Error(`unexpected ${url}`));
	};
	const fail = (): Promise<Buffer> => Promise.reject(new Error('offline'));
	const noLog = (): void => undefined;

	beforeEach(() => setStandingData(null));

	it('downloads, stores and serves the data', async () => {
		const { adapter, files } = fakeAdapter();
		await createStandingDataLoader(adapter, noLog, noLog, serve, () => 1000).refresh();
		expect(getStandingData()?.routes).to.equal(11);
		expect(files.has('standing/routes.csv.gz')).to.equal(true);
		expect(files.has('standing/meta.json')).to.equal(true);
	});

	it('does not download again while the stored files are fresh', async () => {
		const { adapter } = fakeAdapter();
		await createStandingDataLoader(adapter, noLog, noLog, serve, () => 1000).refresh();
		setStandingData(null);

		let downloads = 0;
		const counting = (url: string): Promise<Buffer> => {
			downloads++;
			return serve(url);
		};
		await createStandingDataLoader(adapter, noLog, noLog, counting, () => 1000 + 60 * 60 * 1000).refresh();
		expect(downloads).to.equal(0);
		expect(getStandingData()?.routes).to.equal(11);
	});

	it('keeps using stored data when a refresh fails, without a warning', async () => {
		const { adapter } = fakeAdapter();
		await createStandingDataLoader(adapter, noLog, noLog, serve, () => 1000).refresh();
		setStandingData(null);

		const warnings: string[] = [];
		await createStandingDataLoader(
			adapter,
			noLog,
			m => warnings.push(m),
			fail,
			() => 1000 + 25 * 60 * 60 * 1000,
		).refresh();
		expect(getStandingData()?.routes).to.equal(11);
		expect(warnings).to.have.length(0);
	});

	it('warns once when nothing is stored and the download fails', async () => {
		const { adapter } = fakeAdapter();
		const warnings: string[] = [];
		const loader = createStandingDataLoader(
			adapter,
			noLog,
			m => warnings.push(m),
			fail,
			() => 1000,
		);
		await loader.refresh();
		await loader.refresh();
		expect(warnings).to.have.length(1);
		expect(getStandingData()?.routes).to.equal(0);
	});
});
