import type { AdapterLike } from './types';

/**
 * True when a cached data state was written recently and is not empty, so a
 * download at adapter start can be skipped.
 *
 * @param adapter adapter
 * @param dataId state holding the cached data
 * @param lastUpdateId state holding the ISO timestamp of the last update
 * @param maxAgeMs maximum age in milliseconds
 * @param nowFn clock (replaceable for tests)
 */
export async function isStateFresh(
	adapter: AdapterLike,
	dataId: string,
	lastUpdateId: string,
	maxAgeMs: number,
	nowFn: () => number = Date.now,
): Promise<boolean> {
	try {
		const last = await adapter.getForeignStateAsync(lastUpdateId);
		const ts = Date.parse(String(last?.val || ''));
		if (!Number.isFinite(ts) || nowFn() - ts > maxAgeMs) {
			return false;
		}

		const data = await adapter.getForeignStateAsync(dataId);
		const raw = String(data?.val || '');
		return raw.length > 2 && raw !== '[]';
	} catch {
		return false;
	}
}

/**
 * True when a cached data state already holds data (used to downgrade a
 * failed refresh from a warning to a debug message).
 *
 * @param adapter adapter
 * @param dataId state holding the cached data
 */
export async function hasStateData(adapter: AdapterLike, dataId: string): Promise<boolean> {
	try {
		const data = await adapter.getForeignStateAsync(dataId);
		const raw = String(data?.val || '');
		return raw.length > 2 && raw !== '[]';
	} catch {
		return false;
	}
}
