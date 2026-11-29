import copy
import datetime as dt
import unittest
import publish_deal as p

class ValidationTests(unittest.TestCase):
 def setUp(self):
  stamp=dt.datetime.now(dt.timezone.utc).isoformat()
  self.d=dict(title='A useful product',woot_url='https://sellout.woot.com/offers/example',image='https://example.com/photo.jpg',price=20,comparisons=[dict(store='Retailer',price=50,url='https://example.com/product',checked_at=stamp,notes='Matching model',available=True,matching=True)],pct_below=60,posted_at=stamp,checked_at=stamp,writeup=' '.join(['Original']*35))
 def test_valid_and_deterministic(self): self.assertEqual(p.validate(self.d),p.validate(copy.deepcopy(self.d)))
 def test_amazon_product_identifier(self):
  self.d['amazon_asin']='B00D8P5T0U'
  self.d['amazon_match_notes']='Energizer CR2032 four-pack'
  p.validate(self.d)
  for bad in ('https://example.com', 'B00D8P5T0U?tag=other', '', None):
   self.d['amazon_asin']=bad
   with self.assertRaises(ValueError): p.validate(self.d)
 def test_wrong_savings(self):
  self.d['pct_below']=80
  with self.assertRaises(ValueError): p.validate(self.d)
 def test_lowest_comparison_controls(self):
  c=copy.deepcopy(self.d['comparisons'][0]);c['price']=25;self.d['comparisons'].append(c)
  with self.assertRaises(ValueError): p.validate(self.d)
 def test_stale_comparison(self):
  self.d['comparisons'][0]['checked_at']='2020-01-01T00:00:00Z'
  with self.assertRaises(ValueError): p.validate(self.d)
 def test_mismatched_or_unavailable(self):
  for key in ('matching','available'):
   d=copy.deepcopy(self.d);d['comparisons'][0][key]=False
   with self.assertRaises(ValueError): p.validate(d)
 def test_false_woot_host(self):
  self.d['woot_url']='https://woot.com.example.org/deal'
  with self.assertRaises(ValueError): p.validate(self.d)
 def test_secret_url_and_nan(self):
  for url in ('https://user:secret@example.com/image','http://example.com/image'):
   d=copy.deepcopy(self.d);d['image']=url
   with self.assertRaises(ValueError): p.validate(d)
  self.d['price']=float('nan')
  with self.assertRaises(ValueError): p.validate(self.d)

 def test_amazon_source_deal(self):
  d=copy.deepcopy(self.d)
  d.pop('woot_url')
  d.update(source='amazon', source_url='https://www.amazon.com/dp/B00EO96LL0?tag=linksznn-20', amazon_asin='B00EO96LL0', kind='new')
  slug=p.validate(d)
  self.assertTrue(slug.startswith('a-useful-product-'))
  self.assertEqual(d['source_url'],'https://www.amazon.com/dp/B00EO96LL0?tag=linksznn-20')
  public=p.public_deal(d)
  self.assertEqual(public['source'],'amazon')
  self.assertNotIn('woot_url', public)
  self.assertNotIn('amazon_price', public)
  self.assertNotIn('reference_price', public)
 def test_amazon_buy_link_normalized_and_wrong_tag_rejected(self):
  d=copy.deepcopy(self.d)
  d.pop('woot_url')
  d.update(source='amazon', source_url='https://amazon.com/dp/B00EO96LL0', amazon_asin='B00EO96LL0')
  p.validate(d)
  self.assertEqual(d['source_url'],'https://www.amazon.com/dp/B00EO96LL0?tag=linksznn-20')
  d=copy.deepcopy(self.d); d.pop('woot_url')
  d.update(source='amazon', source_url='https://www.amazon.com/dp/B00EO96LL0?tag=other-20', amazon_asin='B00EO96LL0')
  with self.assertRaises(ValueError): p.validate(d)
 def test_rejects_amazon_named_comparison(self):
  self.d['comparisons'][0]['store']='Amazon'
  with self.assertRaises(ValueError): p.validate(self.d)
 def test_amazon_source_allows_named_manufacturer_comparison(self):
  d=copy.deepcopy(self.d)
  d.pop('woot_url')
  d.update(source='amazon', source_url='https://www.amazon.com/dp/B0DWS4QD67?tag=linksznn-20', amazon_asin='B0DWS4QD67')
  d['comparisons'][0].update(store='LiTHELi Official Store', url='https://www.amazon.com/dp/B0DWS4QD67', notes='Manufacturer official store offer, new and in stock')
  p.validate(d)
 def test_strips_internal_fields(self):
  d=copy.deepcopy(self.d)
  d.update(amazon_price=3.2, reference_price=5.45, comparison={'verdict':'pass'})
  pub=p.public_deal(d)
  self.assertNotIn('amazon_price', pub)
  self.assertNotIn('reference_price', pub)
  self.assertNotIn('comparison', pub)

 def test_useful_pick_amazon_no_discount_fields(self):
  d=copy.deepcopy(self.d)
  d.pop('woot_url'); d.pop('pct_below'); d['comparisons']=[]
  d.update(source='amazon', source_url='https://www.amazon.com/dp/B0HFSDPVQ1?tag=linksznn-20', amazon_asin='B0HFSDPVQ1', kind='useful_pick')
  slug=p.validate(d)
  self.assertTrue(slug.startswith('a-useful-product-'))
  self.assertEqual(d['comparisons'],[])
  self.assertNotIn('pct_below', d)
  pub=p.public_deal(d)
  self.assertEqual(pub['kind'],'useful_pick')
  self.assertEqual(pub['comparisons'],[])
  self.assertNotIn('pct_below', pub)
  self.assertNotIn('amazon_price', pub)
 def test_useful_pick_rejects_pct_below_and_comparisons(self):
  d=copy.deepcopy(self.d)
  d.pop('woot_url')
  d.update(source='amazon', source_url='https://www.amazon.com/dp/B0HFSDPVQ1?tag=linksznn-20', amazon_asin='B0HFSDPVQ1', kind='useful_pick')
  with self.assertRaises(ValueError): p.validate(d)
  d=copy.deepcopy(self.d)
  d.pop('woot_url'); d.pop('pct_below'); d['comparisons']=[]
  d.update(source='amazon', source_url='https://www.amazon.com/dp/B0HFSDPVQ1?tag=linksznn-20', amazon_asin='B0HFSDPVQ1', kind='useful_pick', pct_below=31)
  with self.assertRaises(ValueError): p.validate(d)
 def test_useful_pick_rejects_unknown_kind(self):
  self.d['kind']='pick'
  with self.assertRaises(ValueError): p.validate(self.d)


 def test_walmart_source_deal(self):
  d=copy.deepcopy(self.d); d.pop('woot_url')
  d.update(source='walmart', source_url='https://www.walmart.com/ip/Some-Item-4-Pack/17300623515?classType=VARIANT&athbdg=L1200', kind='new')
  p.validate(d)
  self.assertEqual(d['source_url'],'https://www.walmart.com/ip/Some-Item-4-Pack/17300623515')
  self.assertEqual(d['walmart_item_id'],'17300623515')
  pub=p.public_deal(d); self.assertEqual(pub['source'],'walmart'); self.assertNotIn('woot_url',pub)
  self.assertEqual(p.validate(copy.deepcopy(d)),p.validate(copy.deepcopy(d)))
 def test_target_source_deal(self):
  d=copy.deepcopy(self.d); d.pop('woot_url')
  d.update(source='target', source_url='https://www.target.com/p/rubbermaid-30pc-easy-store/-/A-1011280320?preselect=1#lnk=sametab', kind='new')
  p.validate(d)
  self.assertEqual(d['source_url'],'https://www.target.com/p/rubbermaid-30pc-easy-store/-/A-1011280320')
  self.assertEqual(d['target_tcin'],'1011280320')
  pub=p.public_deal(d); self.assertEqual(pub['source'],'target'); self.assertNotIn('woot_url',pub)
 def test_target_rejects_bad_host_and_self_comparison(self):
  for bad in ('https://target.com.evil.example/p/x/-/A-1011280320','https://www.target.com/s?searchTerm=x'):
   d=copy.deepcopy(self.d); d.pop('woot_url'); d.update(source='target', source_url=bad)
   with self.assertRaises(ValueError): p.validate(d)
  d=copy.deepcopy(self.d); d.pop('woot_url'); d.update(source='target', source_url='https://www.target.com/p/x/-/A-1011280320')
  d['comparisons'][0]['url']='https://www.target.com/p/y/-/A-123456'
  with self.assertRaises(ValueError): p.validate(d)
 def test_walmart_rejects_bad_host_and_self_comparison(self):
  for bad in ('https://walmart.com.evil.example/ip/1/17300623515','https://www.walmart.com/search?q=x'):
   d=copy.deepcopy(self.d); d.pop('woot_url'); d.update(source='walmart', source_url=bad)
   with self.assertRaises(ValueError): p.validate(d)
  d=copy.deepcopy(self.d); d.pop('woot_url'); d.update(source='walmart', source_url='https://www.walmart.com/ip/x/17300623515')
  d['comparisons'][0]['url']='https://www.walmart.com/ip/y/1234567'
  with self.assertRaises(ValueError): p.validate(d)


 def test_non_amazon_sources_preserve_amazon_asin_without_price_fields(self):
  notes='Exact model and color match, verified against UPC'
  for src, extra in (
    ('woot', dict(woot_url='https://sellout.woot.com/offers/example')),
    ('walmart', dict(source='walmart', source_url='https://www.walmart.com/ip/Some-Item/17300623515')),
    ('target', dict(source='target', source_url='https://www.target.com/p/some-item/-/A-1011280320')),
  ):
   d=copy.deepcopy(self.d)
   if src!='woot': d.pop('woot_url')
   d.update(amazon_asin='B0DW973ZKN', amazon_match_notes=notes, amazon_match_checked_at=self.d['checked_at'], **extra)
   p.validate(d)
   pub=p.public_deal(d)
   self.assertEqual(pub['amazon_asin'],'B0DW973ZKN')
   self.assertEqual(pub['amazon_match_notes'],notes)
   self.assertNotIn('amazon_price', pub)
   self.assertNotIn('reference_price', pub)
   if src=='woot':
    self.assertNotIn('source', pub)
   else:
    self.assertEqual(pub['source'],src)

if __name__=='__main__': unittest.main()
