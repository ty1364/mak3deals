# Vietnam storefront visual review

This frontend-only review replaces the simulated package artwork on the storefront with actual reference product photos, introduces a compact shopping-first layout, client-side search and price/name sorting, and a responsive catalog grid (two columns on typical phones). The existing backend, SKU values, sale gates, checkout, partner and production settings are unchanged.

The original supplier-provided image files are not present in the baseline checkout. The five public photo references are mapped by exact SKU in the template, link to their source pages, and are for staging visual review only. They are not approved supplier assets, evidence of availability, or a grant of image rights. Replace with authorized, locally hosted supplier photos before launch. Some source thumbnails are low resolution and S3 shows old/new packaging. Remote image loading can fail; the page uses a neutral fallback rather than invented packaging. No photos are treated as compliance evidence.

Review at /vietnam with the existing staging flag and isolated database. Check widths 360, 390, 768, 1024 and 1440; confirm search/sort, no horizontal overflow, photo load/fallback, unavailable buttons, existing CSRF-protected cart action, tracking and partner links. Run python -m unittest discover -s tests -v. No deployment or live commerce authorization.

