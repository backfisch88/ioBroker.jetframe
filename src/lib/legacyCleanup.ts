import type { AdapterLike } from './types';

const OBSOLETE_STATES = [
	'manufacturerLogoText',
	'manufacturerLogoUrl',
	'logoUrl',
	'jetphotosUrl',
	'jetphotosImageUrl',
	'localLogoUrl',
	'localImageUrl',
	'finalImageUrl',
];

const OBSOLETE_CACHE_DIRS = ['img/jet', 'img/logos', 'img/manufacturer'];

/**
 * One-time clean-up after the photo/logo support was removed: deletes the obsolete state objects
 * and the cached image files. Everything is best effort, a failure never blocks the start.
 */
export async function removeObsoleteImageData(adapter: AdapterLike, dpRoot: string): Promise<void> {
	for (const base of ['current', 'airport', 'overflight']) {
		for (const name of OBSOLETE_STATES) {
			try {
				const id = `${dpRoot}.${base}.${name}`;
				if (await adapter.getForeignObjectAsync(id)) {
					await adapter.delForeignObjectAsync(id);
				}
			} catch {
				// ignore
			}
		}
	}

	try {
		const id = `${dpRoot}.clearImageCache`;
		if (await adapter.getForeignObjectAsync(id)) {
			await adapter.delForeignObjectAsync(id);
		}
	} catch {
		// ignore
	}

	for (const dir of OBSOLETE_CACHE_DIRS) {
		try {
			const files = await adapter.readDirAsync('jetframe.admin', dir);
			for (const f of files || []) {
				if (f?.file) {
					await adapter.unlinkAsync('jetframe.admin', `${dir}/${f.file}`).catch(() => undefined);
				}
			}
		} catch {
			// folder does not exist
		}
	}
}
