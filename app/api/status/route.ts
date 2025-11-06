import { NextResponse } from 'next/server';
import { loadDashboardState } from '../../../lib/storage';

export async function GET() {
  const state = await loadDashboardState();
  return NextResponse.json(state, { headers: { 'cache-control': 'no-store' } });
}
