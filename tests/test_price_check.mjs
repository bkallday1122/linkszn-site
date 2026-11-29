import {describe, it} from 'node:test';
import assert from 'node:assert/strict';
import {amazonProductUrl} from '../src/lib/affiliates.ts';
import {amazonAffiliateUrl, priceCheckRows} from '../src/lib/priceCheck.ts';

const comparison = {
  store: 'JBL',
  price: 66.45,
  url: 'https://www.jbl.com/VIBE-FLEX-2.html',
  notes: "JBL's own store, white, item JBLVFLEX2WHTAM, in stock and ready to ship, free shipping",
  checked_at: '2026-11-29T22:27:20+00:00',
};

describe('price-check table Amazon row', () => {
  it('puts a no-price Amazon affiliate row directly under a Walmart source row', () => {
    const rows = priceCheckRows({
      source: 'walmart',
      source_url: 'https://www.walmart.com/ip/JBL-Vibe-Flex-2-True-Wireless-Earbuds-White/13895355965',
      price: 19.94,
      condition: 'New',
      amazon_asin: 'B0DW973ZKN',
      comparisons: [comparison],
    });
    assert.equal(rows.length, 3);
    assert.equal(rows[0].store, 'Walmart');
    assert.equal(rows[0].priceText, '$19.94');
    assert.equal(rows[1].store, 'Amazon');
    assert.equal(rows[1].priceText, 'Check price on Amazon');
    assert.equal(rows[1].details, 'Affiliate link — we may earn a commission.');
    assert.equal(rows[1].href, 'https://www.amazon.com/dp/B0DW973ZKN?tag=linksznn-20');
    assert.equal(rows[1].rel, 'sponsored nofollow noopener');
    assert.equal(rows[1].noPrice, true);
    assert.equal(rows[1].affiliate, true);
    assert.equal(rows[1].checkedAt, undefined);
    assert.doesNotMatch(rows[1].priceText, /\$|USD|\d/);
    assert.doesNotMatch(rows[1].details, /\$\s*\d|\d+\.\d{2}/);
    assert.equal(rows[2].store, 'JBL');
    assert.equal(rows[2].priceText, '$66.45');
    assert.equal(rows[2].href, comparison.url);
  });

  it('does not duplicate Amazon when the source itself is Amazon', () => {
    const rows = priceCheckRows({
      source: 'amazon',
      source_url: 'https://www.amazon.com/dp/B00EO96LL0?tag=linksznn-20',
      amazon_asin: 'B00EO96LL0',
      price: 6,
      condition: 'New',
      comparisons: [{store: 'Target', price: 11.99, url: 'https://www.target.com/p/x/-/A-1', notes: 'Same bottle', checked_at: '2026-11-29T15:00:00-05:00'}],
    });
    assert.equal(rows[0].store, 'Amazon');
    assert.equal(rows[0].priceText, '$6.00');
    assert.equal(rows.filter(r => r.store === 'Amazon').length, 1);
    assert.equal(amazonAffiliateUrl({source: 'amazon', amazon_asin: 'B00EO96LL0', price: 6}), null);
    assert.equal(rows[1].store, 'Target');
  });

  it('omits the Amazon row when no verified ASIN exists', () => {
    const rows = priceCheckRows({
      source: 'woot',
      woot_url: 'https://sellout.woot.com/offers/example',
      price: 20,
      comparisons: [{store: 'Retailer', price: 50, url: 'https://example.com/product', notes: 'Matching model', checked_at: '2026-11-29T12:00:00-05:00'}],
    });
    assert.equal(rows.map(r => r.store).join(','), 'Woot,Retailer');
    assert.equal(amazonAffiliateUrl({source: 'woot', price: 20}), null);
    assert.equal(amazonAffiliateUrl({source: 'walmart', amazon_asin: 'not-an-asin', price: 20}), null);
  });

  it('builds the public Associates URL without a price query', () => {
    assert.equal(amazonProductUrl('B0DW973ZKN'), 'https://www.amazon.com/dp/B0DW973ZKN?tag=linksznn-20');
    assert.throws(() => amazonProductUrl('short'));
  });
});
