import { expect } from 'chai';
import * as http from 'node:http';
import { startWebServer } from './webServer';
import type { AdapterLike } from './types';

const PORT = 18193;

function get(path: string): Promise<{ status: number; type: string; body: Buffer; headers: http.IncomingHttpHeaders }> {
	return new Promise((resolve, reject) => {
		http.get({ host: '127.0.0.1', port: PORT, path }, res => {
			const chunks: Buffer[] = [];
			res.on('data', c => chunks.push(c));
			res.on('end', () =>
				resolve({
					status: res.statusCode || 0,
					headers: res.headers,
					type: String(res.headers['content-type'] || ''),
					body: Buffer.concat(chunks),
				}),
			);
		}).on('error', reject);
	});
}

describe('webServer – blank aircraft images and display options', () => {
	let server: http.Server;

	before(async () => {
		const adapter = {
			log: { warn: () => {}, debug: () => {}, info: () => {}, error: () => {} },
		} as unknown as AdapterLike;
		server = startWebServer(adapter, {
			dpRoot: 'jetframe.0',
			webPort: PORT,
			visualSource: 'current',
			webLang: 'en',
			tailLivery: true,
			fleetOverlay: () => ({ v: 1, airlines: { DLH: ['B788'] }, aliases: {}, learned: [] }),
		});
		await new Promise<void>(resolve => server.once('listening', () => resolve()));
	});

	after(() => {
		server.close();
	});

	it('reports the visual source and tail livery flag in /config', async () => {
		const res = await get('/config');
		const cfg = JSON.parse(res.body.toString('utf8'));
		expect(cfg.visualSource).to.equal('current');
		expect(cfg.tailLivery).to.equal(true);
	});

	it('lists the shipped blank images', async () => {
		const res = await get('/aircraft/index.json');
		expect(res.status).to.equal(200);
		expect(JSON.parse(res.body.toString('utf8')).types).to.include('A21N');
	});

	it('serves a blank image as PNG', async () => {
		const res = await get('/aircraft/A21N.png');
		expect(res.status).to.equal(200);
		expect(res.type).to.equal('image/png');
		expect(res.body.subarray(1, 4).toString('ascii')).to.equal('PNG');
	});

	it('serves the placeholder model for types without their own image', async () => {
		const own = await get('/aircraft/A21N.png');
		const res = await get('/aircraft/ZZZZ.png');
		expect(res.status).to.equal(200);
		expect(res.type).to.equal('image/png');
		expect(res.body.equals(own.body)).to.equal(true);

		const idx = JSON.parse((await get('/aircraft/index.json')).body.toString('utf8'));
		expect(idx.fallback).to.equal('A21N');
	});

	it('rejects odd names', async () => {
		for (const p of ['/aircraft/a21n.png', '/aircraft/..%2Fframe.html', '/aircraft/A21N.png.exe']) {
			const res = await get(p);
			expect(res.status, p).to.equal(404);
		}
	});

	it('serves fin masks, with the same family fallback as the images', async () => {
		const own = await get('/aircraft/tail/A320.png');
		expect(own.status).to.equal(200);
		expect(own.type).to.equal('image/png');
		expect(own.body.subarray(1, 4).toString('ascii')).to.equal('PNG');
		const rel = await get('/aircraft/tail/A322.png');
		expect(rel.status).to.equal(200);
		expect(rel.headers['x-jetframe-placeholder']).to.be.a('string');
	});

	it('serves the fin quad of the resolved type', async () => {
		const res = await get('/aircraft/tail/A322.json');
		expect(res.status).to.equal(200);
		expect(res.type).to.include('application/json');
		const q = JSON.parse(res.body.toString('utf8')).quad;
		expect(q).to.have.length(4);
		expect(q[0][1]).to.be.lessThan(q[2][1]);
	});

	it('serves paint masks of the blank that is shown for the type', async () => {
		const own = await get('/aircraft/paint/A21N_fuselage.png');
		expect(own.status).to.equal(200);
		expect(own.type).to.equal('image/png');
		const prof = await get('/aircraft/paint/A21N.json');
		expect(prof.status).to.equal(200);
		expect(JSON.parse(prof.body.toString('utf8')).top).to.be.an('array');
		// same stand-in as the blank image (relative, else placeholder), so mask and picture always match
		for (const p of ['/aircraft/paint/A322.json', '/aircraft/paint/ZZZZ_fuselage.png']) {
			expect((await get(p)).status, p).to.equal(200);
		}
		expect((await get('/aircraft/paint/A321.json')).body.toString()).to.not.equal(
			(await get('/aircraft/paint/A21N.json')).body.toString(),
		);
		expect((await get('/aircraft/paint/a21n.json')).status).to.equal(404);
	});

	it('has complete paint masks and a fuselage profile for every aircraft blank', async () => {
		const types = [
			'A20N',
			'A21N',
			'A319',
			'A320',
			'A321',
			'A333',
			'A359',
			'A388',
			'AT76',
			'B38M',
			'B738',
			'B763',
			'B77W',
			'B789',
			'BCS3',
			'CRJ9',
			'DH8D',
			'E190',
			'A124',
			'A337',
			'A3ST',
			'A400',
			'AN12',
			'AN24',
			'AN26',
			'B190',
			'B350',
			'BE20',
			'BE36',
			'BE58',
		];
		for (const t of types) {
			for (const f of ['_fuselage.png', '_engine.png', '_stab.png']) {
				const r = await get(`/aircraft/paint/${t}${f}`);
				expect(r.status, t + f).to.equal(200);
				expect(r.type, t + f).to.equal('image/png');
			}
			const prof = JSON.parse((await get(`/aircraft/paint/${t}.json`)).body.toString('utf8'));
			expect(prof.xNose, t).to.be.greaterThan(prof.xTail);
			expect(prof.top.length, t).to.equal(prof.bottom.length);
			expect(
				prof.top.every((p: number[], i: number) => p[1] < prof.bottom[i][1]),
				t,
			).to.equal(true);
		}
	});

	it('rejects odd tail artwork names and serves nothing that is not there', async () => {
		for (const p of [
			'/aircraft/tails/..%2Findex.json',
			'/aircraft/tails/A.svg',
			'/aircraft/tails/x.svg.png',
			'/aircraft/tails/../frame.html',
			'/aircraft/tail/a320.png',
			'/aircraft/tails/doesnotexist-1.svg',
		]) {
			const res = await get(p);
			expect(res.status, p).to.equal(404);
		}
	});

	it('serves the render stylesheet', async () => {
		const res = await get('/jetframeRender.css');
		expect(res.status).to.equal(200);
		expect(res.type).to.include('text/css');
	});

	it('serves the learned fleet overlay without caching', async () => {
		const res = await get('/aircraft/tails/fleetObserved.json');
		expect(res.status).to.equal(200);
		expect(res.headers['cache-control']).to.equal('no-store');
		expect(JSON.parse(res.body.toString()).airlines.DLH).to.deep.equal(['B788']);
	});
});
