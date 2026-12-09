---
name: stanford-library-apis
description: Use Stanford Libraries public APIs for digital objects, IIIF, embedding, PURL metadata, library hours, and Earthworks geospatial data. Trigger when user mentions Stanford Libraries, Stanford Digital Repository, Digital Stacks, PURL, IIIF, embed.stanford.edu, stacks.stanford.edu, library-hours.stanford.edu, Earthworks, earthworks.stanford.edu, GeoBlacklight, or wants to fetch/download Stanford digital objects, metadata, manifests, images, GIS layers, scanned maps, or library hours. Use this skill for API discovery, constructing requests, parsing responses, and automating workflows with these services.
---

# Stanford Libraries APIs Skill

## Overview
Stanford Libraries provides public facing APIs documented at https://api.library.stanford.edu/. This skill covers:
- Digital Stacks
- Embed
- IIIF
- Library Hours
- PURL
- Earthworks (geospatial data; not on api.library.stanford.edu)

## Base URLs
- Digital Stacks: `https://stacks.stanford.edu`
- Embed: `https://embed.stanford.edu`
- PURL: `https://purl.stanford.edu`
- Library Hours: `https://library-hours.stanford.edu`
- Earthworks: `earthworks.stanford.edu` (see the Earthworks section; it may block scripted requests)

## API Reference

### Digital Stacks
**Downloading a file**
```
GET /file/{id}/{file_name}
```
- `id` url required: digital object ID, e.g. `ab123cd4567`
- `file_name` url required: filename with extension
- CORS enabled, supports HTTP Accept headers for partial/resumable downloads
- Access controls apply

Example: `https://stacks.stanford.edu/file/qq826dq9111/neighborhood-stats_2661_20130512.csv`

**Downloading all files for object**
```
GET /object/{id}
```
Returns zip archive of all accessible content.
Example: `https://stacks.stanford.edu/object/qq826dq9111`

Also serves IIIF Image v2 API.

### Embed
**oEmbed**
```
GET /embed
```
Params:
- `format` query optional default `json` : `json` | `xml`
- `maxheight` query optional
- `maxwidth` query optional
- `hide_title` query optional default `false`

Example: `https://embed.stanford.edu/embed?url=https://purl.stanford.edu/fw090jw3474`

**iframe**
```
GET /iframe
```
Params:
- `url` query required: PURL URL
- `maxwidth` query optional
- `hide_title` query optional

Example: `https://embed.stanford.edu/iframe?url=https://purl.stanford.edu/fw090jw3474`

### IIIF
**Presentation v2**
```
GET /{id}/iiif/manifest
```
Base: `https://purl.stanford.edu`
Example: `https://purl.stanford.edu/wy323vc0101/iiif/manifest`

**Presentation v3 ALPHA**
```
GET /{id}/iiif3/manifest
```
Internal use, may change.

**Image v2**
Base: `https://stacks.stanford.edu`
Follows IIIF Image API 2.1 spec.
Example: `https://stacks.stanford.edu/image/iiif/wy323vc0101%2F36105115643962_0002/full/full/0/default.jpg`

### Library Hours
Uses JSON:API spec.

**Hours query**
```
GET /libraries/{library_id}/locations/{location_id}.json?from={start_date}&to={end_date}
```
Params:
- `library_id` url required
- `start_date` query optional ISO `YYYY-MM-DD`
- `end_date` query optional ISO `YYYY-MM-DD`

Examples:
- All libraries: `https://library-hours.stanford.edu/libraries.json`
- One library: `https://library-hours.stanford.edu/libraries/green.json`
- One location: `https://library-hours.stanford.edu/libraries/green/locations/information-center.json`
- Date range: `https://library-hours.stanford.edu/libraries/green.json?from=2025-12-01&to=2025-12-07`

No dates → current calendar week. Only `from` → single day. Dates a few years back return HTTP 400 (the `from=2019-08-01` example in the upstream docs does), so use recent dates.

**Legacy deprecated**
```
GET /api/v1/library/{library_id}/location/{location_id}/hours/for/{when}
```
`when` = `today` or ISO date.
Example: `https://library-hours.stanford.edu/api/v1/library/green/location/information-center/hours/for/today`

### PURL
**Persistent access**
```
GET /{id}
```
Example: `https://purl.stanford.edu/wy323vc0101`

**Public XML**
```
GET /{id}.xml
```
Returns identity, relationships, content, rights, bibliographic, version, release, thumbnail.

**Public MODS**
```
GET /{id}.mods
```
Returns MODS XML metadata.

### Earthworks (geospatial data)
Earthworks is Stanford's GeoBlacklight search app for GIS layers and scanned maps. It is not documented on api.library.stanford.edu. Stanford-held layers are Stanford Digital Repository objects, so once you have the druid, the PURL, Digital Stacks and IIIF endpoints above work for them.

**IDs**
An Earthworks record id is `stanford-` plus the druid: `stanford-cr288qn9438` is druid `cr288qn9438`.
Record page: `https://earthworks.stanford.edu/catalog/stanford-{druid}`

**Metadata record (OpenGeoMetadata Aardvark)**
```
GET /catalog/{earthworks_id}/raw
```
Returns the GeoBlacklight Aardvark JSON record. Sample records are saved in this repo at `metadata/raw.json` and `metadata/stanford-*/raw.json`. Useful fields:
- `dct_title_s`, `dct_format_s` (e.g. `Shapefile`, `GeoTIFF`)
- `dct_accessRights_s`: `Public` or `Restricted`
- `gbl_wxsIdentifier_s`: OGC layer name, e.g. `druid:bs983qk3369`
- `dcat_bbox`, `locn_geometry`: extent
- `dct_references_s`: a JSON *string* (parse it again) mapping reference types to URLs:
  - `http://schema.org/url`: PURL page
  - `http://schema.org/downloadUrl`: Stacks zip of the object
  - `https://oembed.com`: oEmbed viewer
  - `http://www.opengis.net/def/serviceType/ogc/wms` (also `wfs`, `wcs`): OGC service endpoint; use the URL from the record rather than a hard-coded host
  - `https://openindexmaps.org`: index map GeoJSON (index maps only)

Earthworks may answer scripted requests with an HTML "Request Rejected" page, sometimes with HTTP 200. Check the content type before parsing. For automated work, prefer PURL and Stacks, which take the druid directly.

**Getting the data by druid**
- File list and access: `GET https://purl.stanford.edu/{druid}.json` (Cocina JSON; used by this repo's `metadata/stacks_urls.json`, not on api.library.stanford.edu). File names are under `structural.contains[].structural.contains[].filename`; `access.download` is `world` or `stanford`.
- Whole object (shapefile or GeoTIFF plus metadata): Stacks `/object/{druid}`, e.g. `https://stacks.stanford.edu/object/cr288qn9438`
- Cloud-optimized files, when the object has them: FlatGeobuf, PMTiles, GeoJSON, COG, e.g.
  - `https://stacks.stanford.edu/file/cr288qn9438/alameda2014.fgb`
  - `https://stacks.stanford.edu/file/cr288qn9438/alameda2014.pmtiles`
  - `https://stacks.stanford.edu/file/bb223nv3920/Pretoria_landcover_t1_cog.tif`
- Restricted layers (`Restricted` / `access.download: stanford`): Stacks answers with a 302 redirect to `/file/auth/...`, which needs a Stanford login.

## Usage Patterns

When user requests:
- Fetch/download Stanford digital object → use Digital Stacks `/file/{id}/{file_name}` or `/object/{id}`
- Embed object in web page → use Embed `/embed` or `/iframe`
- Get IIIF manifest/image → construct IIIF Presentation/Image URLs
- Get library opening hours → use Library Hours JSON:API
- Get metadata → use PURL `.xml` or `.mods`
- Find/download GIS data or scanned maps → map the Earthworks id to a druid, then use PURL `.json` for the file list and Stacks for the files; use the Earthworks `/raw` record for Aardvark metadata and OGC endpoints

Always validate object ID format and handle access errors. Provide example curl commands and explain parameters.

## Output Format
Provide clear request URLs, parameters table, example curl, and response description. Cite the docs page for the API used:
- Digital Stacks: https://api.library.stanford.edu/docs/digital-stacks/api/
- Embed: https://api.library.stanford.edu/docs/embed/api/
- IIIF: https://api.library.stanford.edu/docs/iiif/api/
- Library Hours: https://api.library.stanford.edu/docs/library-hours/api/
- PURL: https://api.library.stanford.edu/docs/purl/api/

## Notes
- Access controls may restrict Digital Stacks downloads.
- IIIF v3 is ALPHA, avoid for production.
- Library Hours legacy API is deprecated.
- Earthworks may block scripted requests; PURL and Stacks do not need it.

## Checking the examples
Run `python3 skills/stanford-library-apis/scripts/check_links.py` from the repository root to request every example URL in this skill and its references. It exits 1 if any fail. Offline tests: `python3 -m unittest discover -s skills/stanford-library-apis/scripts`.
