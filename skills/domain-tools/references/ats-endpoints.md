# Direct Public ATS Endpoints

## Supported Public ATS Ingestion Endpoints

| Platform | Endpoint Pattern | Format | Authentication | Ingestion Method |
| :--- | :--- | :--- | :--- | :--- |
| **Greenhouse** | `boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true` | JSON | None (Public) | Direct HTTP GET; parse `jobs` array |
| **Lever** | `api.lever.co/v0/postings/{company_slug}?mode=json` | JSON | None (Public) | Direct HTTP GET; parse postings array |
| **Ashby** | `api.ashbyhq.com/posting-api/job-board/{company_slug}` | JSON | None (Public) | Direct HTTP GET; parse job postings array |

## Regional B2B Modalities & Terms

- **United Kingdom & Ireland**: `contract`, `outside ir35`, `day rate`, `daily rate`
- **Switzerland & DACH**: `mandat`, `freelance`, `tagessatz`, `chf / tag`, `tjm`
- **GCC & Middle East**: `contract`, `retainer`, `interim`, `fractional`, `consultancy`
- **France & Benelux**: `prestation`, `indépendant`, `tjm`, `portage salarial`
- **Brazil & LATAM**: `pj`, `pessoa jurídica`, `prestador de serviços`, `contrato pj`
