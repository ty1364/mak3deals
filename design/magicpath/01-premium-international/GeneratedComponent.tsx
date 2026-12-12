import React, { useState } from 'react';
const P = [["Trung Nguyên", "Premium Blend · 425g", 19.99, "https://bizweb.dktcdn.net/thumb/small/100/447/200/products/slide35-a108e835-6f6e-4848-a816-30aaba6006f0.jpg?v=1708500008877"], ["Trung Nguyên", "Legend Classic 3-in-1 · 204g", 9.99, "https://sudospaces.com/rootsvn/2025/02/tea00200-large.png"], ["Bảo Tín", "Chồn Nâu S3 Black · 500g", 16.99, "https://down-vn.img.susercontent.com/file/vn-11134207-81ztc-mlrwtnsd34sv5f"], ["Bảo Tín", "Chồn Nâu S4 Gold · 500g", 16.99, "https://media.tripmap.vn/marketplace/2026/05/ca-phe-chon-bao-tin-500g-mau-moi-s4-huong-moka-gia-108k-vi-rang-xay-dam-da-1779796847-nzpbrs-380x380.webp"], ["Bảo Tín", "S3/S4 Coffee Duo · 1kg", 29.99, "https://p16-oec-sg.ibyteimg.com/tos-alisg-i-aphluv4xwc-sg/3d6d94638be6430bb555c6dfda51dfc0~tplv-aphluv4xwc-resize-jpeg%3A800%3A800.jpeg?dr=15584&from=1826719393&idc=my&ps=933b5bde&shcp=607f11de&shp=6ce186a1&t=555f072d"]] as [string, string, number, string][];
const sourcingReferences = ["https://shopee.vn/product/195688286/4149333868", "https://shopee.vn/product/195688286/4605928965", "https://shopee.vn/product/94279461/21254683698", "https://tripmart.vn/product/ca-phe-chon-bao-tin-500g-mau-moi-s4-huong", "https://metric.vn/ereport/ca-phe-bao-tin"];
const T = {
  "bg": "#f9f7f2",
  "ink": "#242b26",
  "accent": "#24513e",
  "hero": "#e5e9df",
  "headline": "Good things come from Vietnam.",
  "sub": "Discover everyday favorites and specialty finds, sourced from Vietnam.",
  "serif": true,
  "layout": "editorial"
};
export const GeneratedComponent = () => {
  const [q, Q] = useState('');
  const [sort, S] = useState('featured');
  const [cat, C] = useState('All products');
  const [detail, D] = useState<number | null>(null);
  const [saved, V] = useState<number[]>([]);
  const [only, O] = useState(false);
  const cats = ['All products', 'Coffee & tea', 'Food & pantry', 'Home & living', 'Style & accessories', 'Gifts'];
  let items = P.map((p, i) => ({
    p,
    i
  })).filter(({
    p,
    i
  }) => (!only || saved.includes(i)) && (cat === 'All products' || cat === 'Coffee & tea') && p.join(' ').toLowerCase().includes(q.toLowerCase()));
  if (sort === 'low') items.sort((a, b) => a.p[2] - b.p[2]);
  if (sort === 'high') items.sort((a, b) => b.p[2] - a.p[2]);
  return <div style={{
    background: T.bg,
    color: T.ink,
    fontFamily: 'Arial,sans-serif',
    minHeight: '100vh',
    fontSize: 14
  }}><div style={{
      background: T.ink,
      color: 'white',
      textAlign: 'center',
      padding: 8,
      fontSize: 11,
      letterSpacing: 1
    }}>VIETNAM → UNITED STATES · DESIGN PREVIEW · NO LIVE SALES</div><header style={{
      background: 'white',
      padding: '20px 4%',
      display: 'flex',
      gap: 32,
      alignItems: 'center',
      borderBottom: '1px solid #ddd'
    }}><div style={{
        fontSize: 30,
        fontWeight: 900,
        letterSpacing: -2
      }}>mak<span style={{
          color: T.accent
        }}>3</span>deals<span style={{
          fontSize: 11,
          display: 'block',
          letterSpacing: 2,
          fontWeight: 500
        }}>THE VIETNAM MARKET</span></div><input aria-label="Search" value={q} onChange={e => Q(e.target.value)} placeholder="Search Vietnamese products, brands and more" style={{
        flex: 1,
        padding: 15,
        background: '#f5f5f5',
        border: '1px solid #ddd',
        borderRadius: 5,
        minWidth: 0
      }} /><button onClick={() => O(!only)} style={{
        border: 0,
        background: 'white',
        cursor: 'pointer'
      }}>♡ Saved ({saved.length})</button><span>Bag · 0</span></header><nav style={{
      display: 'flex',
      gap: 30,
      padding: '16px 4%',
      background: 'white',
      flexWrap: 'wrap'
    }}>{cats.map(x => <button key={x} onClick={() => {
        C(x);
        O(false);
      }} style={{
        border: 0,
        background: 'transparent',
        fontWeight: cat === x ? 800 : 400,
        color: cat === x ? T.accent : T.ink,
        cursor: 'pointer'
      }}>{x}</button>)}</nav><main style={{
      maxWidth: 1440,
      margin: 'auto',
      padding: '22px 4% 50px'
    }}><section style={{
        background: T.hero,
        display: 'grid',
        gridTemplateColumns: T.layout === 'market' ? '1fr 1fr' : '1.15fr 1fr',
        minHeight: 260,
        overflow: 'hidden',
        borderRadius: T.layout === 'heritage' ? 0 : 12
      }}><div style={{
          padding: '34px 44px',
          alignSelf: 'center'
        }}><div style={{
            fontSize: 11,
            letterSpacing: 3,
            fontWeight: 700,
            color: T.accent
          }}>DISCOVER THE COLLECTION</div><h1 style={{
            fontSize: 48,
            lineHeight: 1.04,
            letterSpacing: -1.8,
            fontFamily: T.serif ? 'Georgia,serif' : 'Arial,sans-serif',
            margin: '14px 0'
          }}>{T.headline}</h1><p style={{
            lineHeight: 1.6,
            maxWidth: 390
          }}>{T.sub}</p><button onClick={() => {
            C('Coffee & tea');
            O(false);
            document.getElementById('catalog')?.scrollIntoView({
              behavior: 'smooth'
            });
          }} style={{
            background: T.accent,
            color: 'white',
            padding: '13px 24px',
            border: 0,
            borderRadius: 4,
            cursor: 'pointer',
            fontWeight: 700
          }}>Explore coffee →</button></div><div style={{
          position: 'relative',
          display: 'grid',
          placeItems: 'center',
          padding: 20,
          background: T.layout === 'heritage' ? '#cda16b' : 'transparent'
        }}><div style={{
            display: 'flex',
            gap: 12,
            alignItems: 'center',
            justifyContent: 'center',
            width: '100%'
          }}>{P.slice(0, 2).map((p, i) => <div key={p[1]} style={{
              width: i === 0 ? '46%' : '32%',
              aspectRatio: '1/1',
              background: 'white',
              padding: 12,
              boxShadow: '0 14px 35px #00000015',
              transform: 'rotate(' + (i === 0 ? -5 : 6) + 'deg)'
            }}><img src={p[3]} alt={p[1]} style={{
                width: '100%',
                height: '100%',
                objectFit: 'contain'
              }} onError={e => {
                e.currentTarget.style.visibility = 'hidden';
              }} /></div>)}</div><small style={{
            position: 'absolute',
            bottom: 12,
            right: 18
          }}>Reference photography</small></div></section><div id="catalog" style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'end',
        margin: '28px 0 16px',
        gap: 20
      }}><div><div style={{
            color: T.accent,
            fontSize: 11,
            fontWeight: 800,
            letterSpacing: 2
          }}>SHOP VIETNAM</div><h2 style={{
            fontSize: 28,
            margin: '6px 0',
            fontFamily: T.serif ? 'Georgia,serif' : 'Arial,sans-serif'
          }}>{only ? 'Saved products' : cat === 'All products' ? 'Discover our first collection' : cat}</h2><span style={{
            color: '#666'
          }}>{items.length} products · Proposed US prices</span></div><select aria-label="Sort" value={sort} onChange={e => S(e.target.value)} style={{
          background: 'white',
          padding: 10,
          border: '1px solid #ccc'
        }}><option value="featured">Featured</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option></select></div><div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit,minmax(185px,1fr))',
        gap: 16
      }}>{items.map(({
          p,
          i
        }) => <article key={i} style={{
          background: 'white',
          border: '1px solid #e0ded9',
          borderRadius: 8,
          overflow: 'hidden',
          position: 'relative',
          display: 'flex',
          flexDirection: 'column'
        }}><button aria-label="Save product" onClick={() => V(saved.includes(i) ? saved.filter(x => x !== i) : [...saved, i])} style={{
            position: 'absolute',
            right: 10,
            top: 10,
            background: 'white',
            border: '1px solid #ddd',
            borderRadius: 30,
            width: 34,
            height: 34,
            fontSize: 20,
            cursor: 'pointer',
            zIndex: 1
          }}>{saved.includes(i) ? '♥' : '♡'}</button><button onClick={() => D(i)} style={{
            border: 0,
            background: '#fff',
            aspectRatio: '1.12',
            padding: 20,
            cursor: 'pointer',
            display: 'grid',
            placeItems: 'center'
          }}><img src={p[3]} alt={p[1]} style={{
              width: '100%',
              height: 170,
              objectFit: 'contain'
            }} onError={e => {
              e.currentTarget.style.display = 'none';
              e.currentTarget.parentElement!.textContent = 'Photo pending';
            }} /></button><div style={{
            padding: 15,
            display: 'flex',
            flexDirection: 'column',
            flex: 1,
            borderTop: '1px solid #eee'
          }}><small style={{
              color: '#666'
            }}>{p[0]}</small><b style={{
              fontSize: 16,
              margin: '7px 0 15px'
            }}>{p[1]}</b><strong style={{
              fontSize: 24,
              marginTop: 'auto'
            }}>${p[2].toFixed(2)}</strong><button onClick={() => D(i)} style={{
              marginTop: 13,
              padding: 11,
              background: T.accent,
              color: 'white',
              border: 0,
              borderRadius: 4,
              cursor: 'pointer'
            }}>View product</button><small style={{
              textAlign: 'center',
              marginTop: 8,
              color: '#666'
            }}>Coming soon</small></div></article>)}</div>{!items.length && <div style={{
        padding: 40,
        textAlign: 'center',
        background: 'white'
      }}>No products in this view. <button onClick={() => {
          C('All products');
          Q('');
          O(false);
        }}>Browse all</button></div>}<footer style={{
        marginTop: 32,
        padding: '20px 0',
        borderTop: '1px solid #ddd',
        display: 'flex',
        justifyContent: 'space-between'
      }}><b>mak3deals</b><span>Supplier, shipping and compliance review pending.</span></footer></main>{detail !== null && <div role="dialog" aria-modal="true" style={{
      position: 'fixed',
      inset: 0,
      background: '#0007',
      display: 'grid',
      placeItems: 'center',
      zIndex: 20
    }}><div style={{
        background: 'white',
        padding: 30,
        maxWidth: 440,
        borderRadius: 12
      }}><button onClick={() => D(null)} style={{
          float: 'right'
        }}>Close ×</button><img src={P[detail][3]} alt={P[detail][1]} style={{
          width: '100%',
          height: 220,
          objectFit: 'contain'
        }} /><h2>{P[detail][0]} {P[detail][1]}</h2><h3>${P[detail][2].toFixed(2)}</h3><p>Proposed price. This item is unavailable until supplier and import review is complete.</p><p><a href={sourcingReferences[detail]} target="_blank" rel="noreferrer" style={{
            color: T.accent,
            textDecoration: 'underline'
          }}>Vietnamese sourcing reference (design review)</a></p><button disabled>Not available yet</button></div></div>}</div>;
};