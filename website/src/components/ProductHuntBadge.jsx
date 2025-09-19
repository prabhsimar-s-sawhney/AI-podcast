import React from 'react';

function ProductHuntBadge() {
  return (
    <a 
      href="https://www.producthunt.com/products/nyze?embed=true&utm_source=badge-featured&utm_medium=badge&utm_source=badge-nyze" 
      target="_blank" 
      rel="noopener noreferrer"
      style={{ display: 'block', textAlign: 'center', margin: '20px 0' }}
    >
      <img 
        src="https://api.producthunt.com/widgets/embed-image/v1/featured.svg?post_id=969669&theme=light&t=1749185913694" 
        alt="Nyze - Podcasts Crafted Uniquely for you | Product Hunt" 
        style={{ width: '250px', height: '54px' }} 
        width="250" 
        height="54" 
      />
    </a>
  );
}

export default ProductHuntBadge; 