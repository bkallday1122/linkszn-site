import {amazonProductUrl} from './affiliates.ts';
import {amazonHost, isAmazonSource, isValidAmazonAsin, money, sourceName} from './dealMeta.ts';

export type Comparison = {
  store: string;
  price: number;
  url?: string;
  notes?: string;
  checked_at?: string;
};

export type DealLike = {
  source?: string;
  source_url?: string;
  woot_url?: string;
  price: number;
  condition?: string;
  amazon_asin?: string;
  comparisons?: Comparison[];
  checked_at?: string;
  posted_at?: string;
};

export type PriceCheckRow = {
  store: string;
  href?: string | null;
  rel?: string;
  priceText: string;
  details: string;
  checkedAt?: string | null;
  affiliate?: boolean;
  noPrice?: boolean;
};

export function amazonAffiliateUrl(deal: DealLike): string | null {
  if (isAmazonSource(deal) || !isValidAmazonAsin(deal.amazon_asin)) return null;
  return amazonProductUrl(deal.amazon_asin);
}

export function priceCheckRows(deal: DealLike): PriceCheckRow[] {
  const rows: PriceCheckRow[] = [{
    store: sourceName(deal),
    priceText: money(deal.price),
    details: deal.condition || 'New',
  }];
  const amazonUrl = amazonAffiliateUrl(deal);
  if (amazonUrl) {
    rows.push({
      store: 'Amazon',
      href: amazonUrl,
      rel: 'sponsored nofollow noopener',
      priceText: 'Check price on Amazon',
      details: 'Affiliate link — we may earn a commission.',
      affiliate: true,
      noPrice: true,
    });
  }
  for (const c of deal.comparisons || []) {
    const hideLink = amazonHost(c.url);
    rows.push({
      store: c.store,
      href: hideLink ? null : (c.url || null),
      rel: hideLink ? undefined : 'nofollow noopener',
      priceText: money(c.price),
      details: c.notes || 'Matching model and condition',
      checkedAt: c.checked_at || deal.checked_at || deal.posted_at || null,
    });
  }
  return rows;
}
