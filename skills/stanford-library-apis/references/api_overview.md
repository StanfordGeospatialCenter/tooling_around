# Stanford Libraries API Documentation

Source: https://api.library.stanford.edu/

## Overview
Stanford Libraries creates many user facing applications that provide services to patrons, researchers, and the general public. This site services as documentation to the public facing application programming interfaces (APIs) that Stanford Libraries provides.

## Available APIs

### 1. Digital Stacks
Base URL: `https://stacks.stanford.edu`

#### Downloading a file
```
GET /file/{id}/{file_name}
```
Parameters:
- `id` (url, required): The ID of a digital object, e.g. `ab123cd4567`
- `file_name` (url, required): File name with extension, e.g. `test.pdf`

Example:
`https://stacks.stanford.edu/file/qq826dq9111/neighborhood-stats_2661_20130512.csv`

CORS enabled. Supports HTTP Accept headers for partial/resumable downloads. Access controls enabled.

#### Downloading all files for a given object
```
GET /object/{id}
```
Parameters:
- `id` (url, required): ID of digital object

Example:
`https://stacks.stanford.edu/object/qq826dq9111` → returns `qq826dq9111.zip`

#### IIIF Services
Digital Stacks serves IIIF web services. See IIIF API docs.

### 2. Embed
Base URL: `https://embed.stanford.edu`

#### oEmbed
```
GET /embed
```
Parameters:
- `format` query, optional, default `json`: `json` or `xml`
- `maxheight` query, optional: Maximum height
- `maxwidth` query, optional: Maximum width
- `hide_title` query, optional, default `false`: Hide title

Example:
`https://embed.stanford.edu/embed?url=https://purl.stanford.edu/fw090jw3474`

#### iframe
```
GET /iframe
```
Parameters:
- `url` query, required: URL of PURL
- `maxwidth` query, optional
- `hide_title` query, optional

Example:
`https://embed.stanford.edu/iframe?url=https://purl.stanford.edu/fw090jw3474`

Returns HTML iframe for embedding.

### 3. IIIF
Base URL: `https://purl.stanford.edu` and `https://stacks.stanford.edu`

#### Presentation v2 API
```
GET /{id}/iiif/manifest
```
Parameters:
- `id` url, required

Example:
`https://purl.stanford.edu/wy323vc0101/iiif/manifest`

#### Presentation v3 API (ALPHA)
```
GET /{id}/iiif3/manifest
```
Internal use; may change.

#### IIIF Image v2 API
Base URL: `https://stacks.stanford.edu`
Follows IIIF Image API spec v2.1

Example full size image:
`https://stacks.stanford.edu/image/iiif/wy323vc0101%2F36105115643962_0002/full/full/0/default.jpg`

### 4. Library Hours
Base URL: `https://library-hours.stanford.edu`
Uses JSON:API specification.

#### Hours for When
```
GET /libraries/{library_id}/locations/{location_id}.json?from={start_date}&to={end_date}
```
Parameters:
- `library_id` url, required, e.g. `green`
- `start_date` params, optional ISO 8601 `YYYY-MM-DD`
- `end_date` params, optional ISO 8601 `YYYY-MM-DD`

Examples:
- All libraries: `https://library-hours.stanford.edu/libraries.json`
- One library: `https://library-hours.stanford.edu/libraries/green.json`
- One library one location: `https://library-hours.stanford.edu/libraries/green/locations/information-center.json`
- Date range: `https://library-hours.stanford.edu/libraries/green.json?from=2025-12-01&to=2025-12-07`

If no dates provided, returns current calendar week. If only `from` provided, returns single day. Dates a few years back return HTTP 400 (the upstream docs' `from=2019-08-01` example does), so use recent dates.

#### Legacy API (Deprecated)
Base URL: `https://library-hours.stanford.edu`
```
GET /api/v1/library/{library_id}/location/{location_id}/hours/for/{when}
```
`when` = `today` or ISO date.

Example: `https://library-hours.stanford.edu/api/v1/library/green/location/information-center/hours/for/today`

### 5. PURL
Base URL: `https://purl.stanford.edu`

Persistent URL service for Stanford Digital Repository.

#### Persistent citable access
```
GET /{id}
```
Example: `https://purl.stanford.edu/wy323vc0101`

#### Public XML
```
GET /{id}.xml
```
Returns public metadata: identity, object relationships, content, availability, bibliographic, version, release, thumbnail.

Example: `https://purl.stanford.edu/wy323vc0101.xml`

#### Public MODS
```
GET /{id}.mods
```
Returns public metadata in MODS XML.

Example: `https://purl.stanford.edu/wy323vc0101.mods`

---

Links:
- Digital Stacks: https://api.library.stanford.edu/docs/digital-stacks/api/
- Embed: https://api.library.stanford.edu/docs/embed/api/
- IIIF: https://api.library.stanford.edu/docs/iiif/api/
- Library Hours: https://api.library.stanford.edu/docs/library-hours/api/
- PURL: https://api.library.stanford.edu/docs/purl/api/
