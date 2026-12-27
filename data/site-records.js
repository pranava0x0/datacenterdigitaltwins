window.SITE_RECORDS = {
  "schema_version": 1,
  "categories": [
    "zoning",
    "air",
    "water",
    "power",
    "compliance"
  ],
  "sites": {
    "vantage-va2": {
      "schema_version": 1,
      "twin": "vantage-va2",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "deq-74242",
          "category": "air",
          "title": "DEQ registration 74242: stationary source assessment",
          "authority": "Virginia DEQ",
          "url": "https://www.deq.virginia.gov/home/showpublisheddocument/35701/639132500689870000",
          "document_date": "2026-04-27",
          "accessed": "2026-12-01",
          "status": "Agency assessment; underlying permit revisions need reconciliation",
          "scope": "Vantage VA2, 22435 Glenn Drive, Sterling",
          "summary": "The assessment describes the September 2023 air permit for eight gas turbines, 40 emergency diesel sets and two black-start sets. This is a historical permit description, not a current installed inventory.",
          "model_use": "Resolve the difference from the twin\u2019s 51 diesel sets before using the outage case as an installed-equipment claim.",
          "locator": "Assessment p.3; indexed agency excerpt reviewed, PDF download blocked",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "vantage-va2",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32618",
        "bounds_m": [
          288322.7854532054,
          4318138.767607516,
          290762.7854532054,
          4320578.767607516
        ],
        "bbox_wgs84": [
          -77.44468410525153,
          38.98667194880185,
          -77.4157802392203,
          39.00922655962496
        ],
        "size_px": 244,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2A_18STJ_20190725_1_L2A",
            "acquired": "2019-07-25T16:02:32.166000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_18STJ_20190725_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2019/7/S2A_18STJ_20190725_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2019/7/S2A_18STJ_20190725_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.093472,
            "crop_obscured_percent": 0.013,
            "review": "context-reviewed",
            "image": "data/imagery/vantage-va2/2019-07-25.jpg",
            "sha256": "8a57a27ef4e522bc1588625815e511d66ab3a50e767af43b9e0193087dc3dd62"
          },
          {
            "item_id": "S2B_18STJ_20220813_0_L2A",
            "acquired": "2022-08-13T16:02:30.399000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18STJ_20220813_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2022/8/S2B_18STJ_20220813_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2022/8/S2B_18STJ_20220813_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.106837,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/vantage-va2/2022-08-13.jpg",
            "sha256": "600c078d7843065160b5da2264eb2921eefb8800b143b775471a07abc3cfd1e3"
          },
          {
            "item_id": "S2A_18STJ_20240909_0_L2A",
            "acquired": "2024-09-09T16:12:23.333000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_18STJ_20240909_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2024/9/S2A_18STJ_20240909_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2024/9/S2A_18STJ_20240909_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000899,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/vantage-va2/2024-09-09.jpg",
            "sha256": "11139b3f4bfc64d055ea30a5603f85c4a54e4904c9dff093139620e36274443b"
          },
          {
            "item_id": "S2B_18STJ_20260603_0_L2A",
            "acquired": "2026-06-03T16:02:23.554000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18STJ_20260603_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2026/6/S2B_18STJ_20260603_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/TJ/2026/6/S2B_18STJ_20260603_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.001387,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/vantage-va2/2026-06-03.jpg",
            "sha256": "8b9605d9f6e8341f0c6b841c230f79a2173dfeffe4033b67110cc54cb0c8a6d6"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "great-oak-aws-manassas": {
      "schema_version": 1,
      "twin": "great-oak-aws-manassas",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "deq-74129",
          "category": "air",
          "title": "Air permit lead: registration 74129",
          "authority": "Virginia DEQ",
          "url": "https://deq.virginia.gov/home/showpublisheddocument/25815/638628727334530000",
          "document_date": null,
          "accessed": "2026-11-30",
          "status": "Source lead; signed document not reverified",
          "scope": "Tanner Way campus attribution in existing model research; confirm building/parcel match",
          "summary": "Existing model research associates this permit with Caterpillar diesel sets. The PDF was inaccessible in this review.",
          "model_use": "Verify permit ownership, phase and generator count against the actual modeled halls.",
          "locator": "Existing site.json equipment configuration; download returned 403",
          "evidence": "prior-review"
        },
        {
          "id": "pwc-noise-2026",
          "category": "compliance",
          "title": "County noise enforcement update",
          "authority": "Prince William County",
          "url": "https://www.pwcva.gov/noise/",
          "document_date": null,
          "accessed": "2026-12-01",
          "status": "County rule information; not a site inspection",
          "scope": "County-wide; applicability and measurement metric must be checked",
          "summary": "The county identifies changes to steady tonal noise enforcement effective May 1, 2026. The model\u2019s legacy A-weighted comparison does not evaluate all of these provisions.",
          "model_use": "Obtain operative code, weighting, receiver and exception rules before interpreting a modeled dBA value as compliance.",
          "locator": "Noise violations page, steady tonal noise update",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "great-oak-aws-manassas",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32618",
        "bounds_m": [
          281220.8367947331,
          4289395.997860544,
          283220.8367947331,
          4291395.997860544
        ],
        "bbox_wgs84": [
          -77.51734085777778,
          38.72615986747218,
          -77.49372202263625,
          38.74465914528074
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_17SQC_20190730_1_L2A",
            "acquired": "2019-07-30T16:02:50.633000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_17SQC_20190730_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QC/2019/7/S2B_17SQC_20190730_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QC/2019/7/S2B_17SQC_20190730_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.041734,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/great-oak-aws-manassas/2019-07-30.jpg",
            "sha256": "d35c254ce2d817cf7949e3a52944bbb8530442d9f2d168b7debaddc34f5f5f97"
          },
          {
            "item_id": "S2B_17SQD_20220813_0_L2A",
            "acquired": "2022-08-13T16:02:31.466000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_17SQD_20220813_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QD/2022/8/S2B_17SQD_20220813_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QD/2022/8/S2B_17SQD_20220813_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.010076,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/great-oak-aws-manassas/2022-08-13.jpg",
            "sha256": "1cdc5ad57adbc76161dc9b5608e4faa76b2893db43107e9c2f6016694d3b43a7"
          },
          {
            "item_id": "S2A_17SQD_20240909_0_L2A",
            "acquired": "2024-09-09T16:12:24.033000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_17SQD_20240909_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QD/2024/9/S2A_17SQD_20240909_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QD/2024/9/S2A_17SQD_20240909_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.001068,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/great-oak-aws-manassas/2024-09-09.jpg",
            "sha256": "3d8a61aad746f99bfb4a51ae22e304736a055c4384b7c037527f573833a8c7e4"
          },
          {
            "item_id": "S2A_17SQD_20260603_1_L2A",
            "acquired": "2026-06-03T16:12:41.034000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_17SQD_20260603_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QD/2026/6/S2A_17SQD_20260603_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/QD/2026/6/S2A_17SQD_20260603_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.001725,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/great-oak-aws-manassas/2026-06-03.jpg",
            "sha256": "1ef740b0c97882ffeaceb5ebc9c19073f1c7bb9aea99f04ff54ee3b358c65adf"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "cyrusone-chandler-az": {
      "schema_version": 1,
      "twin": "cyrusone-chandler-az",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "ordinance-5033",
          "category": "zoning",
          "title": "Data-center zoning Ordinance 5033",
          "authority": "City of Chandler",
          "url": "https://www.chandleraz.gov/sites/default/files/departments/development-services/PLH22-0053-Ordinance-No-5033-Data-Center.pdf",
          "document_date": null,
          "accessed": "2026-12-01",
          "status": "Published ordinance; existing-campus applicability unresolved",
          "scope": "City-wide requirements, not CyrusOne\u2019s individual PAD approval",
          "summary": "The ordinance requires explicit Planned Area Development approval for data centers and sets pre-construction sound assessment and neighborhood-notification requirements.",
          "model_use": "Acquire the campus PAD approvals and dated baseline study; the displayed 50 dBA comparator is not a numeric limit from this ordinance.",
          "locator": "Sections 35-200 and 35-2214, pp.1\u20133",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "cyrusone-chandler-az",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32612",
        "bounds_m": [
          416858.69984391093,
          3680452.461140527,
          418858.69984391093,
          3682452.461140527
        ],
        "bbox_wgs84": [
          -111.89280801699981,
          33.25987447460666,
          -111.87115418969226,
          33.278064637128594
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_12SVB_20190513_1_L2A",
            "acquired": "2019-05-13T18:25:10.584000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_12SVB_20190513_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2019/5/S2B_12SVB_20190513_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2019/5/S2B_12SVB_20190513_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.000457,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-chandler-az/2019-05-13.jpg",
            "sha256": "37b4dedbf3ba984103948b6f26b62c8a6b8d3768113f0f114eb4ccfb5f9d8c59"
          },
          {
            "item_id": "S2B_12SVB_20220613_0_L2A",
            "acquired": "2022-06-13T18:15:09.495000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_12SVB_20220613_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2022/6/S2B_12SVB_20220613_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2022/6/S2B_12SVB_20220613_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000119,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-chandler-az/2022-06-13.jpg",
            "sha256": "8c5c8491f3c1357392cab4fd26e3ad58c1696e2ea793f5a882a12601bb43f888"
          },
          {
            "item_id": "S2B_12SVB_20240913_0_L2A",
            "acquired": "2024-09-13T18:25:02.179000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_12SVB_20240913_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2024/9/S2B_12SVB_20240913_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2024/9/S2B_12SVB_20240913_0_L2A/SCL.tif",
            "tile_cloud_percent": 9.6e-05,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-chandler-az/2024-09-13.jpg",
            "sha256": "06d8b83242f79a7498009311dcf8c4b644679218e7d73b6983fff9ea81e724d4"
          },
          {
            "item_id": "S2C_12SVB_20260508_0_L2A",
            "acquired": "2026-05-08T18:15:06.662000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_12SVB_20260508_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2026/5/S2C_12SVB_20260508_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/VB/2026/5/S2C_12SVB_20260508_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000604,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-chandler-az/2026-05-08.jpg",
            "sha256": "d47e69fd36ecd4deadf5b72586ac92e6b04d9a7f7bbeae1548fd9dee707892a0"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "dataone-vineland": {
      "schema_version": 1,
      "twin": "dataone-vineland",
      "reviewed": "2026-12-27",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "njdep-26-p44",
          "category": "air",
          "title": "Air enforcement: 62 natural-gas generators",
          "authority": "New Jersey DEP",
          "url": "https://dep.nj.gov/newsrel/26_0044/",
          "document_date": "2026-09-22",
          "accessed": "2026-12-27",
          "status": "Initial enforcement announcement; NJDEP subsequently announced a consent order December 21, 2026.",
          "scope": "DataOne Vineland; inspection July 29, 2026",
          "summary": "DEP announced a $1.07 million penalty for installing and operating 62 large natural-gas generators without required permits. This is an agency enforcement finding, not a statement of the present operating or appeal status.",
          "model_use": "Correct diesel descriptions; obtain the unit schedule and source spectra: the model uses a gas-engine overall level but inherits a diesel spectral shape.",
          "locator": "News release 26/P044, opening paragraphs",
          "evidence": "primary-reviewed"
        },
        {
          "id": "dep-followup",
          "category": "compliance",
          "title": "Enforcement follow-up needed",
          "authority": "New Jersey DEP",
          "url": "https://dep.nj.gov/newsrel/26_0044/",
          "document_date": "2026-09-22",
          "accessed": "2026-12-01",
          "status": "Open evidence gap after enforcement announcement",
          "scope": "Same facility and generator inventory",
          "summary": "The announcement identifies the order and penalty. Payment, appeal, subsequent permits and compliance with the order are not established by this record.",
          "model_use": "Request the order, response, subsequent inspection and generator shutdown/operation logs.",
          "locator": "News release 26/P044",
          "evidence": "primary-reviewed"
        },
        {
          "id": "njdep-26-p58",
          "category": "compliance",
          "title": "December consent-order announcement",
          "authority": "New Jersey DEP",
          "url": "https://dep.nj.gov/newsrel/26_0058/",
          "document_date": "2026-12-21",
          "accessed": "2026-12-27",
          "status": "Consent order announced; original order and implementation not independently verified",
          "scope": "DataOne Vineland, later agency-reported inventory",
          "summary": "NJDEP announced a finalized administrative consent order describing 58 generators remaining, a $486,000 settlement payment and phased shutdown/removal obligations. The NJDEP announcement lists $1,485,000 mitigation funding; the Governor\u2019s December 21 announcement gives $1.45 million. The signed order could not be retrieved, so the exact amount, payment, completion and subsequent operating status remain unverified.",
          "model_use": "Distinguish September 62-set historical model from later reported inventory. No evidence of current dispatch or compliance. The two official announcements were accessible through indexed text only.",
          "locator": "NJDEP release 26/P058, opening paragraphs; compare Governor December 21 release 20261221b",
          "evidence": "reported-lead"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "dataone-vineland",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32618",
        "bounds_m": [
          497542.863359199,
          4363214.160130379,
          499542.863359199,
          4365214.160130379
        ],
        "bbox_wgs84": [
          -75.02855235350371,
          39.41844702878246,
          -75.00531063919709,
          39.436471797822875
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_18SVJ_20190730_1_L2A",
            "acquired": "2019-07-30T16:02:28.143000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18SVJ_20190730_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2019/7/S2B_18SVJ_20190730_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2019/7/S2B_18SVJ_20190730_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.051841,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dataone-vineland/2019-07-30.jpg",
            "sha256": "50a56a613e62234b553c38b42f1a14c5cc9a8e470bcb1391b585778aa9a13b10"
          },
          {
            "item_id": "S2B_18SVJ_20220813_0_L2A",
            "acquired": "2022-08-13T16:02:23.268000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18SVJ_20220813_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2022/8/S2B_18SVJ_20220813_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2022/8/S2B_18SVJ_20220813_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.002419,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dataone-vineland/2022-08-13.jpg",
            "sha256": "0ca4ecdfc2f09fc3c9170746af0e82ba46d902863ec4a8e12ea959ea9f8f1b40"
          },
          {
            "item_id": "S2B_18SVJ_20240908_0_L2A",
            "acquired": "2024-09-08T15:52:25.677000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18SVJ_20240908_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2024/9/S2B_18SVJ_20240908_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2024/9/S2B_18SVJ_20240908_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.099465,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dataone-vineland/2024-09-08.jpg",
            "sha256": "58741fbedd1ea1a649decd0c32f0cda1ba211894cd87a8bd108c8fd0fbdd0bb7"
          },
          {
            "item_id": "S2B_18SVJ_20260504_0_L2A",
            "acquired": "2026-05-04T16:02:17.085000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18SVJ_20260504_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2026/5/S2B_18SVJ_20260504_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/S/VJ/2026/5/S2B_18SVJ_20260504_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.010806,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dataone-vineland/2026-05-04.jpg",
            "sha256": "a14572cade01ab3bfa2dc063dd0b9bfad54de5700361715925a6554d5625c30d"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "marathon-granbury-tx": {
      "schema_version": 1,
      "twin": "marathon-granbury-tx",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "nuisance-2024",
          "category": "compliance",
          "title": "Residents\u2019 private-nuisance lawsuit",
          "authority": "Earthjustice, counsel for plaintiffs",
          "url": "https://earthjustice.org/press/2024/granbury-residents-sue-local-bitcoin-mine-over-health-threatening-noise-pollution",
          "document_date": "2024-10-07",
          "accessed": "2026-12-01",
          "status": "Suit filed; allegations, not adjudicated findings",
          "scope": "Citizens Concerned About Wolf Hollow v. Marathon; Granbury mine",
          "summary": "Plaintiffs\u2019 counsel announced a Texas state-court lawsuit alleging nuisance from continuous mining noise. No final merits decision was reviewed here.",
          "model_use": "Collect docket history and geolocated calibrated measurements; allegations are not model validation.",
          "locator": "Filing announcement and linked legal document",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "marathon-granbury-tx",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32614",
        "bounds_m": [
          618086.8980172719,
          3577569.463126318,
          620086.8980172719,
          3579569.463126318
        ],
        "bbox_wgs84": [
          -97.74535801178017,
          32.32855389359747,
          -97.72385988194989,
          32.34680527267086
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2A_14SPA_20190818_0_L2A",
            "acquired": "2019-08-18T17:24:57.488000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_14SPA_20190818_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2019/8/S2A_14SPA_20190818_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2019/8/S2A_14SPA_20190818_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.646251,
            "crop_obscured_percent": 1.05,
            "review": "context-reviewed",
            "image": "data/imagery/marathon-granbury-tx/2019-08-18.jpg",
            "sha256": "49ace61d7caa582718ae4be9de0586917dd4a823d49a24f2137538ebd78f2e99"
          },
          {
            "item_id": "S2B_14SPA_20220926_0_L2A",
            "acquired": "2022-09-26T17:24:55.094000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_14SPA_20220926_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2022/9/S2B_14SPA_20220926_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2022/9/S2B_14SPA_20220926_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.001089,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/marathon-granbury-tx/2022-09-26.jpg",
            "sha256": "4246e2d899a30c28e698d9f9ec0f4e654a4517935a89d5daca92fa130684c35e"
          },
          {
            "item_id": "S2A_14SPA_20240910_0_L2A",
            "acquired": "2024-09-10T17:24:53.374000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_14SPA_20240910_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2024/9/S2A_14SPA_20240910_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2024/9/S2A_14SPA_20240910_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.001506,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/marathon-granbury-tx/2024-09-10.jpg",
            "sha256": "b903aa622419c9431c4a31032200da5bfe8126a665f758efff46a3d76d24642c"
          },
          {
            "item_id": "S2B_14SPA_20260816_0_L2A",
            "acquired": "2026-08-16T17:24:46.550000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_14SPA_20260816_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2026/8/S2B_14SPA_20260816_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/PA/2026/8/S2B_14SPA_20260816_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.010894,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/marathon-granbury-tx/2026-08-16.jpg",
            "sha256": "e7d1482019d659a6b79d129e779559a2aa3bc7a1fb6e78084abd477de108337f"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "xai-southaven-colonial-hills": {
      "schema_version": 1,
      "twin": "xai-southaven-colonial-hills",
      "reviewed": "2026-12-27",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "mdeq-068000119",
          "category": "air",
          "title": "Air construction authorization 068000119",
          "authority": "Mississippi DEQ",
          "url": "https://opc.deq.state.ms.us/ai_info.aspx?ai=12592",
          "document_date": "2026-03-11",
          "accessed": "2026-12-01",
          "status": "Listed in agency facility register",
          "scope": "MZX Tech LLC, AI 12592, 2875 Stanton Road, Southaven",
          "summary": "The register lists an air-construction authorization starting March 11, 2026. The register alone does not provide the complete permit conditions or establish which turbines are operating.",
          "model_use": "Join the signed PSD equipment table to modeled turbine IDs and operating phases.",
          "locator": "Facility details: Permits and Alternate/Historic AI Identifiers",
          "evidence": "primary-reviewed"
        },
        {
          "id": "mdeq-msr109658",
          "category": "water",
          "title": "Construction general-permit coverage MSR109658",
          "authority": "Mississippi DEQ",
          "url": "https://opc.deq.state.ms.us/ai_info.aspx?ai=12592",
          "document_date": "2025-10-10",
          "accessed": "2026-12-27",
          "status": "Conflicting register entries; construction coverage status requires confirmation from the underlying agency documents.",
          "scope": "MZX Tech LLC site; construction coverage, not a water-supply contract",
          "summary": "The register lists historical coverage dates October 10, 2025\u2013January 31, 2027. Active Coverages and Current Status entries dated September 14, 2026 also list a construction modification and Coverage Terminated respectively for the same ID. The register warns of potential transcription errors. Present coverage and water allocation are not established.",
          "model_use": "Obtain the coverage letter and stormwater plan; keep potable/cooling-water agreements as a separate gap.",
          "locator": "Permits and Alternate/Historic AI Identifiers; Active Coverages Available Online; Current Status of General Permit Applications (MSR109658 rows)",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "xai-southaven-colonial-hills",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32615",
        "bounds_m": [
          769130.7052663122,
          3874817.924462875,
          771130.7052663122,
          3876817.924462875
        ],
        "bbox_wgs84": [
          -90.05183576652215,
          34.979657231136,
          -90.02930184314192,
          34.99820194596486
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2A_16SBD_20190829_1_L2A",
            "acquired": "2019-08-29T16:53:59.823000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_16SBD_20190829_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/S/BD/2019/8/S2A_16SBD_20190829_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/S/BD/2019/8/S2A_16SBD_20190829_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.000992,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/xai-southaven-colonial-hills/2019-08-29.jpg",
            "sha256": "99dbb8d7a43e5bda30489f04ab7fd562935ddd9906dd8a79a317f336b52e8d1c"
          },
          {
            "item_id": "S2B_16SBD_20220927_0_L2A",
            "acquired": "2022-09-27T16:53:58.994000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_16SBD_20220927_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/S/BD/2022/9/S2B_16SBD_20220927_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/S/BD/2022/9/S2B_16SBD_20220927_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.00138,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/xai-southaven-colonial-hills/2022-09-27.jpg",
            "sha256": "471386ef061beb691b20703d6750b18efa3dc929ade6e69c6edbe15c62b3f987"
          },
          {
            "item_id": "S2A_15SYU_20240613_0_L2A",
            "acquired": "2024-06-13T16:54:06.665000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_15SYU_20240613_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/15/S/YU/2024/6/S2A_15SYU_20240613_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/15/S/YU/2024/6/S2A_15SYU_20240613_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.108487,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/xai-southaven-colonial-hills/2024-06-13.jpg",
            "sha256": "0af0af47ffc217747084c3e52b1da11991dd19fe78b5d7a8fc794e35649ab096"
          },
          {
            "item_id": "S2B_16SBD_20260916_0_L2A",
            "acquired": "2026-09-16T16:53:57.084000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_16SBD_20260916_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/S/BD/2026/9/S2B_16SBD_20260916_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/S/BD/2026/9/S2B_16SBD_20260916_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.923219,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/xai-southaven-colonial-hills/2026-09-16.jpg",
            "sha256": "8fa1ae0dfcfa782f686ffa347c9158dd16bbfaccb437622fd35a0b5884f9bd69"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "stargate-abilene-tx": {
      "schema_version": 1,
      "twin": "stargate-abilene-tx",
      "reviewed": "2026-12-27",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "tceq-182126",
          "category": "air",
          "title": "Longhorn Data Center NSR application",
          "authority": "Texas Commission on Environmental Quality",
          "url": "https://web.archive.org/web/20261129101508/https://www.tceq.texas.gov/downloads/permitting/air/bilingual/pending-permit-notices/182126-pls-english.pdf",
          "document_date": null,
          "accessed": "2026-12-01",
          "status": "Pending-application summary; final disposition not established. TCEQ removed the notice from its pending list by 2026-12-07; the link is the Internet Archive copy of 2026-11-29",
          "scope": "Crusoe Energy Systems LLC; RN112029061; power-generation point 32.50792, \u221299.77722",
          "summary": "The summary identifies applications 182126, GHGPSDTX263 and PSDTX1688 for additional onsite generation. It explicitly warns that application representations may change during review.",
          "model_use": "Do not add proposed capacity to the operating scenario; retrieve final action and unit schedule before changing source counts.",
          "locator": "Plain-language summary, p.1",
          "evidence": "primary-reviewed"
        },
        {
          "id": "tdlr-tabs",
          "category": "zoning",
          "title": "Project Ludicrous accessibility registration",
          "authority": "Texas Department of Licensing and Regulation",
          "url": "https://www.tdlr.texas.gov/TABS/Projects/TABS2025007742",
          "document_date": "2024-12-16",
          "accessed": "2026-12-27",
          "status": "Registration lead; not a zoning or occupancy approval",
          "scope": "One building project at 251 Lancium Way, not the entire campus",
          "summary": "The December 16, 2024 registration describes Building 02 tenant improvements, four data halls and an administrative office within a separately permitted 484,960-square-foot shell. The accessibility register displays Inspection Complete; campus approval, occupancy and electrical capacity are separate questions.",
          "model_use": "Use only to identify the building and retrieve underlying plans; reconcile campus phases separately.",
          "locator": "TABS2025007742, Project Details: Facility Name, Scope of Work, Square Footage, Current Status",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "stargate-abilene-tx",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32614",
        "bounds_m": [
          424693.2826011535,
          3594795.2877421696,
          427653.2826011535,
          3597755.2877421696
        ],
        "bbox_wgs84": [
          -99.80177205726442,
          32.48785068933482,
          -99.77003259665017,
          32.514747410535186
        ],
        "size_px": 296,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2A_14SMB_20190818_1_L2A",
            "acquired": "2019-08-18T17:24:49.897000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_14SMB_20190818_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MB/2019/8/S2A_14SMB_20190818_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MB/2019/8/S2A_14SMB_20190818_1_L2A/SCL.tif",
            "tile_cloud_percent": 8.2e-05,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/stargate-abilene-tx/2019-08-18.jpg",
            "sha256": "7eeabbd43ffea793098233b9baac590b4e81ef05f1a0e8e10c7d26d6509d88e3"
          },
          {
            "item_id": "S2B_14SMB_20220929_0_L2A",
            "acquired": "2022-09-29T17:34:42.488000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_14SMB_20220929_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MB/2022/9/S2B_14SMB_20220929_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MB/2022/9/S2B_14SMB_20220929_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000123,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/stargate-abilene-tx/2022-09-29.jpg",
            "sha256": "5e280b2b4339ddf2775efd2c01f22f12855b369ef20e1f367c3137453abf4292"
          },
          {
            "item_id": "S2B_14SMA_20240928_0_L2A",
            "acquired": "2024-09-28T17:34:57.765000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_14SMA_20240928_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MA/2024/9/S2B_14SMA_20240928_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MA/2024/9/S2B_14SMA_20240928_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000112,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/stargate-abilene-tx/2024-09-28.jpg",
            "sha256": "5e4a0d0755286c70d089e0a881585a69cdf23e22f964baa47a5b4a5a474f15a0"
          },
          {
            "item_id": "S2C_14SMB_20260513_0_L2A",
            "acquired": "2026-05-13T17:24:48.478000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_14SMB_20260513_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MB/2026/5/S2C_14SMB_20260513_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/14/S/MB/2026/5/S2C_14SMB_20260513_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.001486,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/stargate-abilene-tx/2026-05-13.jpg",
            "sha256": "9cf21eb9d07289979ac7c46130d17f0f3dc42467e44577416fde318a110584c2"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "aws-new-carlisle-in": {
      "schema_version": 1,
      "twin": "aws-new-carlisle-in",
      "reviewed": "2026-12-27",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "idem-sbn100",
          "category": "air",
          "title": "SBN100 Part 70 permit T141-47750-00642",
          "authority": "Indiana Department of Environmental Management",
          "url": "https://permits.air.idem.in.gov/47750f.pdf",
          "document_date": "2025-01-28",
          "accessed": "2026-12-27",
          "status": "Issued permit; later amendments not exhaustively reviewed",
          "scope": "SBN100, 55001 Larrison Boulevard; does not cover every New Carlisle source",
          "summary": "The issued permit describes 234 critical emergency generators rated 2,750 kW each, nine house generators and five ancillary generators. Section A identifies its equipment description as informational. Installation, simultaneous operation and current inventory remain unverified. The 643.5 MW critical-only standby nameplate sum does not establish the separate 450 MW modeled IT estimate.",
          "model_use": "Map SBN100 permit equipment to modeled buildings; keep SBN201 and other permit sources separate.",
          "locator": "Permit cover, printed pp.5\u20136, \u00a7\u00a7A.2\u2013A.3, and printed p.27, \u00a7D.1 disclaimer (PDF pp.4, 8\u20139 and 30)",
          "evidence": "primary-reviewed"
        },
        {
          "id": "iurc-46314",
          "category": "water",
          "title": "Water service territory and settlement, Cause 46314",
          "authority": "Indiana Utility Regulatory Commission",
          "url": "https://www.in.gov/iurc/files/ord_46314_042926.pdf",
          "document_date": "2026-04-29",
          "accessed": "2026-12-01",
          "status": "Order approves regulatory ordinance and settlement",
          "scope": "New Carlisle municipal service territory; AWS appears in service testimony",
          "summary": "The order approves Ordinance 1478 and a settlement governing service territory and capacity-dependent service. It references existing water agreements; it is not an AWS-specific consumption limit.",
          "model_use": "Map the permitted campus to the service territory, then obtain its supply contract and meters; do not assign the utility\u2019s total capacity to this site.",
          "locator": "Order pp.16\u201318; settlement pp.21\u201322",
          "evidence": "primary-reviewed"
        },
        {
          "id": "aws-water-disclosure",
          "category": "water",
          "title": "Company water-use disclosure",
          "authority": "Amazon, via South Bend Regional Chamber",
          "url": "https://www.sbrchamber.com/pages/how-amazon-uses-water-responsibly-at-new-carlisle/?ctaid=13",
          "document_date": null,
          "accessed": "2026-12-01",
          "status": "Company-reported historical withdrawals and separate projection",
          "scope": "32-building, two-parcel campus; broader than the SBN100 permit modeled here",
          "summary": "Amazon reports 42.2 million gallons withdrawn January\u2013August 2026, including roughly 21.8 million for construction. Its 18 million gallons/year cooling estimate describes completed-campus operation, excludes domestic use and is not that period\u2019s measured cooling consumption.",
          "model_use": "Acquire utility meter exports and map their service boundaries before calibrating water use per modeled building or MW.",
          "locator": "Our Water Use Today; Efficient by Design",
          "evidence": "primary-reviewed"
        },
        {
          "id": "ads-water-sewer-contract",
          "category": "water",
          "title": "ADS water and sewer infrastructure agreement lead",
          "authority": "St. Joseph County / Indiana Finance Authority reference",
          "url": "https://www.sjcindiana.gov/AgendaCenter/ViewFile/Agenda/_07232024-2008",
          "document_date": null,
          "accessed": "2026-12-01",
          "status": "Agreement referenced by state report; executed copy not retrieved",
          "scope": "Two Indiana Enterprise Center sites, county infrastructure",
          "summary": "The Indiana Finance Authority report identifies the July 23, 2024 agenda packet and an ADS reimbursement agreement. This link is a retrieval lead; the signed agreement and amendments remain unreviewed.",
          "model_use": "Retrieve executed agreement and South Bend wastewater-service terms; infrastructure funding does not quantify current water demand.",
          "locator": "IFA HEA 1406 section 27 report, p.98 footnotes 230d\u2013e; primary agenda returned 403",
          "evidence": "reported-lead"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "aws-new-carlisle-in",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32616",
        "bounds_m": [
          541721.3456983783,
          4612059.082676323,
          546061.3456983783,
          4616399.082676323
        ],
        "bbox_wgs84": [
          -86.49889194404435,
          41.658952739768544,
          -86.446432281588,
          41.698281443062974
        ],
        "size_px": 434,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_16TEM_20190712_1_L2A",
            "acquired": "2019-07-12T16:42:04.585000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_16TEM_20190712_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2019/7/S2B_16TEM_20190712_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2019/7/S2B_16TEM_20190712_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.000405,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-new-carlisle-in/2019-07-12.jpg",
            "sha256": "3fb1852a4498f8dff6fe052f4760e402f35db87092f63883014d6c0b793ea205"
          },
          {
            "item_id": "S2B_16TEM_20220616_0_L2A",
            "acquired": "2022-06-16T16:41:59.644000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_16TEM_20220616_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2022/6/S2B_16TEM_20220616_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2022/6/S2B_16TEM_20220616_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000421,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-new-carlisle-in/2022-06-16.jpg",
            "sha256": "5201484bbf86e4bf484f2727748409c364bdd45393f56281ae1be5404e05c615"
          },
          {
            "item_id": "S2A_16TEM_20240921_0_L2A",
            "acquired": "2024-09-21T16:51:53.149000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_16TEM_20240921_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2024/9/S2A_16TEM_20240921_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2024/9/S2A_16TEM_20240921_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.003355,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-new-carlisle-in/2024-09-21.jpg",
            "sha256": "ee7771edf6abcc5bc07d0931325de110e9b7209b55800f9a4a3561a901c07169"
          },
          {
            "item_id": "S2C_16TEM_20260911_0_L2A",
            "acquired": "2026-09-11T16:51:49.575000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_16TEM_20260911_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2026/9/S2C_16TEM_20260911_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2026/9/S2C_16TEM_20260911_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.004437,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-new-carlisle-in/2026-09-11.jpg",
            "sha256": "603d1f47f22f9fa8f2eeeb70f0f11411db475d3473a932a90f0fb1e3d7619e7b"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "aws-salem-township-pa": {
      "schema_version": 1,
      "twin": "aws-salem-township-pa",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "pa-40-00158c",
          "category": "air",
          "title": "Plan-approval application 40-00158C",
          "authority": "Pennsylvania DEP / Pennsylvania Bulletin",
          "url": "https://www.pacodeandbulletin.gov/secure/pabulletin/data/vol56/56-17/590a.html",
          "document_date": "2026-04-25",
          "accessed": "2026-12-01",
          "status": "Application notice; not proof of final approval",
          "scope": "Amazon Data Services, 1125 Electron Avenue, Salem Township",
          "summary": "The notice describes 109 existing permitted diesel emergency generators and a proposal for 86 additional generators. Reconcile the referenced B approval and earlier 53-unit notice before combining inventories.",
          "model_use": "Keep the 86 proposed units out of the existing-equipment case until final action and installation are documented.",
          "locator": "Air Quality, 40-00158C notice",
          "evidence": "primary-reviewed"
        },
        {
          "id": "talen-ppa",
          "category": "power",
          "title": "Talen\u2013Amazon expanded power purchase agreement",
          "authority": "Talen Energy",
          "url": "https://ir.talenenergy.com/news-releases/news-release-details/talen-energy-expands-nuclear-energy-relationship-amazon",
          "document_date": "2025-06-11",
          "accessed": "2026-12-01",
          "status": "Company announcement of agreement; full executed terms not reviewed",
          "scope": "Susquehanna campus with flexibility for other Pennsylvania sites",
          "summary": "Talen announced up to 1,920 MW at full quantity through 2042, ramping by 2032, and a planned transition to grid delivery with PPL. This is not the current electrical demand of this one twin.",
          "model_use": "Store contracted capacity, delivery schedule and actual energization as different quantities; obtain amendments and delivery evidence.",
          "locator": "Release paragraphs describing PPA, ramp and front-of-meter transition",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "aws-salem-township-pa",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32618",
        "bounds_m": [
          402607.2727998188,
          4547686.380813507,
          404607.2727998188,
          4549686.380813507
        ],
        "bbox_wgs84": [
          -76.15965139488831,
          41.07460455782682,
          -76.13553185391761,
          41.092854273011554
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_18TUL_20190918_1_L2A",
            "acquired": "2019-09-18T16:01:54.063000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18TUL_20190918_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/UL/2019/9/S2B_18TUL_20190918_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/UL/2019/9/S2B_18TUL_20190918_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.088985,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-salem-township-pa/2019-09-18.jpg",
            "sha256": "c710985975551d79ac2bc1f2fee15c2c9e7ac36db497c02f15a79e7225caa009"
          },
          {
            "item_id": "S2B_18TUL_20220813_0_L2A",
            "acquired": "2022-08-13T16:01:58.277000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18TUL_20220813_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/UL/2022/8/S2B_18TUL_20220813_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/UL/2022/8/S2B_18TUL_20220813_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.014313,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-salem-township-pa/2022-08-13.jpg",
            "sha256": "00fbef3364803b321784b46a3b8a969891074f72a3910b294b4995c6d075a2df"
          },
          {
            "item_id": "S2A_18TVL_20240628_0_L2A",
            "acquired": "2024-06-28T16:01:54.174000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_18TVL_20240628_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/VL/2024/6/S2A_18TVL_20240628_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/VL/2024/6/S2A_18TVL_20240628_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.537619,
            "crop_obscured_percent": 0.05,
            "review": "context-reviewed",
            "image": "data/imagery/aws-salem-township-pa/2024-06-28.jpg",
            "sha256": "6115c13813df1e33accc756fd29d1809f394c7c345452004cb6ad317ee74ea27"
          },
          {
            "item_id": "S2B_18TUL_20260603_0_L2A",
            "acquired": "2026-06-03T16:01:51.433000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_18TUL_20260603_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/UL/2026/6/S2B_18TUL_20260603_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/18/T/UL/2026/6/S2B_18TUL_20260603_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.001248,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-salem-township-pa/2026-06-03.jpg",
            "sha256": "f7f5cde2a6b0cd5a9051222b84bf3decfc4f2d1845ef046ed666479720cd789f"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "cyrusone-aurora-il": {
      "schema_version": 1,
      "twin": "cyrusone-aurora-il",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "aurora-2026",
          "category": "zoning",
          "title": "New data-center and warehouse regulations",
          "authority": "City of Aurora",
          "url": "https://www.aurora.il.us/Property-Business/Zoning-and-Planning/New-Data-Center-and-Warehouse-Regulations",
          "document_date": null,
          "accessed": "2026-12-01",
          "status": "Official ordinance index; text and applicability need reconciliation",
          "scope": "New/expanded versus pre-2026 facilities have different provisions",
          "summary": "The city publishes the 2026 ordinance package. Conflicting secondary summaries of numeric limits must be resolved against signed O26-021 and O26-022 and existing-campus provisions.",
          "model_use": "Do not turn the model\u2019s 55 dBA comparator into a compliance finding. Retrieve annual reports and the CyrusOne agreed order.",
          "locator": "City index and linked O26-021/O26-022; index found, direct fetch blocked",
          "evidence": "reported-lead"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "cyrusone-aurora-il",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32616",
        "bounds_m": [
          395673.17346678354,
          4627003.022440133,
          397673.17346678354,
          4629003.022440133
        ],
        "bbox_wgs84": [
          -88.25589954034695,
          41.7880242465116,
          -88.23148382710237,
          41.80629456041017
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2A_16TCM_20190610_1_L2A",
            "acquired": "2019-06-10T16:52:02.509000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_16TCM_20190610_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2019/6/S2A_16TCM_20190610_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2019/6/S2A_16TCM_20190610_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.069273,
            "crop_obscured_percent": 0.04,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-aurora-il/2019-06-10.jpg",
            "sha256": "cdbaeeedf24792380150935932185f5357d7e152480347b395683f301512fd5c"
          },
          {
            "item_id": "S2A_16TCM_20220614_0_L2A",
            "acquired": "2022-06-14T16:52:10.413000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_16TCM_20220614_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2022/6/S2A_16TCM_20220614_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2022/6/S2A_16TCM_20220614_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000441,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-aurora-il/2022-06-14.jpg",
            "sha256": "818f2bb3932f606cd6595bda4793a65bb7f1dc04520a3def6f228044d950ad8d"
          },
          {
            "item_id": "S2A_16TCM_20240911_0_L2A",
            "acquired": "2024-09-11T16:51:57.971000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_16TCM_20240911_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2024/9/S2A_16TCM_20240911_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2024/9/S2A_16TCM_20240911_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.253746,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-aurora-il/2024-09-11.jpg",
            "sha256": "62cde5fce882e9ecf990e05a5bee58d01f6d7b922c324a58e0b0caf791d1e919"
          },
          {
            "item_id": "S2C_16TCM_20260911_0_L2A",
            "acquired": "2026-09-11T16:51:57.625000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_16TCM_20260911_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2026/9/S2C_16TCM_20260911_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/CM/2026/9/S2C_16TCM_20260911_0_L2A/SCL.tif",
            "tile_cloud_percent": 1.094025,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/cyrusone-aurora-il/2026-09-11.jpg",
            "sha256": "0a5e33f5ee9940b222c760a5630a71f8abab0ee4d5247ce74161ca1cbab5ed8f"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "dowagiac-mi": {
      "schema_version": 1,
      "twin": "dowagiac-mi",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "city-site-plan",
          "category": "zoning",
          "title": "City chronology and site-plan application",
          "authority": "City of Dowagiac",
          "url": "https://engage.zencity.io/dowagiac-mi/en-US/projects/data-center-faq-and-updates",
          "document_date": "2026-11-09",
          "accessed": "2026-12-01",
          "status": "City reports complete application received; approval not established",
          "scope": "Alliance Cloud Services / Hyperscale Data campus",
          "summary": "The city records receipt of a complete site-plan application on November 6, 2026. Application receipt is not permit issuance.",
          "model_use": "Acquire approved plans and their equipment/phase schedules before expanding the operating model.",
          "locator": "City FAQ chronology, November 6 and November 9 entries",
          "evidence": "primary-reviewed"
        },
        {
          "id": "noise-2026-01",
          "category": "compliance",
          "title": "Noise ordinance and independent sound study",
          "authority": "City of Dowagiac",
          "url": "https://engage.zencity.io/dowagiac-mi/en-US/projects/data-center-faq-and-updates",
          "document_date": "2026-03-23",
          "accessed": "2026-12-01",
          "status": "Ordinance adopted; compliance testing evidence still needed",
          "scope": "City ordinance 2026-01; campus enforcement research",
          "summary": "The city chronology records two March readings and adoption, and August authorization to hire sound experts. The chronology does not supply raw sound measurements or a final compliance determination.",
          "model_use": "Retrieve calibrated measurement files and receptor coordinates to investigate the national-screen discrepancy.",
          "locator": "City FAQ chronology, March and August entries",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "dowagiac-mi",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32616",
        "bounds_m": [
          573645.9993641719,
          4648414.0206382135,
          575645.9993641719,
          4650414.0206382135
        ],
        "bbox_wgs84": [
          -86.11096729351647,
          41.984099046779924,
          -86.08656930390546,
          42.002299728960374
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_16TEM_20190712_1_L2A",
            "acquired": "2019-07-12T16:42:04.585000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_16TEM_20190712_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2019/7/S2B_16TEM_20190712_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2019/7/S2B_16TEM_20190712_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.000405,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dowagiac-mi/2019-07-12.jpg",
            "sha256": "ccc4adbe4052ac90fa0b437adda8c6982f01036995380e8b672fe9f5a44bcf6f"
          },
          {
            "item_id": "S2B_16TEM_20220616_0_L2A",
            "acquired": "2022-06-16T16:41:59.644000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_16TEM_20220616_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2022/6/S2B_16TEM_20220616_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2022/6/S2B_16TEM_20220616_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000421,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dowagiac-mi/2022-06-16.jpg",
            "sha256": "9dad90129a905fa007670cefafbd270de1f0db5465f27ef0ba1fbb9cbb3f566f"
          },
          {
            "item_id": "S2A_16TEM_20240921_0_L2A",
            "acquired": "2024-09-21T16:51:53.149000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_16TEM_20240921_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2024/9/S2A_16TEM_20240921_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2024/9/S2A_16TEM_20240921_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.003355,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dowagiac-mi/2024-09-21.jpg",
            "sha256": "7e4c23340a5030b13a69018ec6e69a20708180f488b53c903aec54aa5a63545f"
          },
          {
            "item_id": "S2C_16TEM_20260911_0_L2A",
            "acquired": "2026-09-11T16:51:49.575000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_16TEM_20260911_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2026/9/S2C_16TEM_20260911_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/EM/2026/9/S2C_16TEM_20260911_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.004437,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/dowagiac-mi/2026-09-11.jpg",
            "sha256": "27a09d7f238f9ee47de2629d3bfb629d3545846a0837f3645342cf42f393e2b0"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "aws-wilmington-oh": {
      "schema_version": 1,
      "twin": "aws-wilmington-oh",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "ccpa-zoning",
          "category": "zoning",
          "title": "Port Authority presentation: zoning and sound requirements",
          "authority": "Clinton County Port Authority",
          "url": "https://www.chooseclintoncountyoh.org/media/userfiles/subsite_172/files/Proposed%20Investment%20by%20Amazon%20Data%20Services%20-%20Wilmington%20City%20Council%20-%20November%2025,%202025.pdf",
          "document_date": "2025-11-25",
          "accessed": "2026-12-01",
          "status": "Requirements presented; not final site-plan approval",
          "scope": "Proposed AWS Wilmington campus",
          "summary": "The presentation describes residential setbacks, a northern berm and a required noise study. Subsequent rezoning, site-plan decisions and emergency-generator exceptions need the final signed records.",
          "model_use": "Use the requirements as research leads; verify applicability before making compliance comparisons.",
          "locator": "Slide 11",
          "evidence": "primary-reviewed"
        },
        {
          "id": "ccpa-air",
          "category": "air",
          "title": "Backup-generator air permitting",
          "authority": "Clinton County Port Authority",
          "url": "https://www.chooseclintoncountyoh.org/media/userfiles/subsite_172/files/Proposed%20Investment%20by%20Amazon%20Data%20Services%20-%20Wilmington%20City%20Council%20-%20November%2025,%202025.pdf",
          "document_date": "2025-11-25",
          "accessed": "2026-12-01",
          "status": "Permitting in progress at presentation date",
          "scope": "Proposed AWS backup generators",
          "summary": "The deck says AWS was working with Ohio EPA on backup-generator permitting. No issued permit number or final equipment schedule is established by this slide.",
          "model_use": "Replace the reported approximately 250 generators with a phase-specific signed equipment schedule when available.",
          "locator": "Slide 10",
          "evidence": "primary-reviewed"
        },
        {
          "id": "ccpa-power",
          "category": "power",
          "title": "AES Ohio capacity coordination",
          "authority": "Clinton County Port Authority",
          "url": "https://www.chooseclintoncountyoh.org/media/userfiles/subsite_172/files/Proposed%20Investment%20by%20Amazon%20Data%20Services%20-%20Wilmington%20City%20Council%20-%20November%2025,%202025.pdf",
          "document_date": "2025-11-25",
          "accessed": "2026-12-01",
          "status": "Public statement; executed service contract not obtained",
          "scope": "AWS Wilmington campus",
          "summary": "The presentation says AWS worked with AES Ohio on sufficient electric capacity. It does not disclose the binding load ramp, capacity reservation or energization schedule.",
          "model_use": "Do not infer available MW or commissioning from this statement.",
          "locator": "Slide 8",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "aws-wilmington-oh",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32617",
        "bounds_m": [
          252962.41729525695,
          4365904.518009443,
          256022.41729525695,
          4368964.518009443
        ],
        "bbox_wgs84": [
          -83.8703181043463,
          39.407293982253606,
          -83.83368886451187,
          39.435703697114796
        ],
        "size_px": 306,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2A_17SKD_20190922_1_L2A",
            "acquired": "2019-09-22T16:32:36.030000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_17SKD_20190922_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2019/9/S2A_17SKD_20190922_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2019/9/S2A_17SKD_20190922_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.169605,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-wilmington-oh/2019-09-22.jpg",
            "sha256": "1254a0d134fabe337cd69ea94f3206055defd6df04ac7bc29ea37872ea0434d2"
          },
          {
            "item_id": "S2A_17SKD_20220618_0_L2A",
            "acquired": "2022-06-18T16:32:47.171000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_17SKD_20220618_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2022/6/S2A_17SKD_20220618_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2022/6/S2A_17SKD_20220618_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000246,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-wilmington-oh/2022-06-18.jpg",
            "sha256": "b60f88255be4a27c15bbce5db347af05e402522f9444370e1b4c9e3c433fb5ea"
          },
          {
            "item_id": "S2B_17SKD_20240910_0_L2A",
            "acquired": "2024-09-10T16:32:37.352000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_17SKD_20240910_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2024/9/S2B_17SKD_20240910_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2024/9/S2B_17SKD_20240910_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000756,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-wilmington-oh/2024-09-10.jpg",
            "sha256": "8b856980c8ae15b5d9648e459d4a019da3f26c9bbe99cbdd25466ad8d295824a"
          },
          {
            "item_id": "S2B_17SKD_20260602_0_L2A",
            "acquired": "2026-06-02T16:32:31.719000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_17SKD_20260602_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2026/6/S2B_17SKD_20260602_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/S/KD/2026/6/S2B_17SKD_20260602_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.019439,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/aws-wilmington-oh/2026-06-02.jpg",
            "sha256": "9cea5c84111698d6a9c3989f4a993139bf90367121273bdd0ab4ebf692adcdf4"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "related-oracle-saline-mi": {
      "schema_version": 1,
      "twin": "related-oracle-saline-mi",
      "reviewed": "2026-12-01",
      "coverage": "Partial public-record inventory. Approval is not proof that permit conditions are met. Missing documents do not mean no permit or no violation.",
      "records": [
        {
          "id": "consent-judgment",
          "category": "zoning",
          "title": "Consent judgment and site-plan exhibits",
          "authority": "Saline Township / Washtenaw County Circuit Court",
          "url": "https://salinetownship.org/wp-content/uploads/2026/09/SalineDataCenterConsentJudgmentFinalExecutionCopy492124804975v1.pdf",
          "document_date": "2025-10-15",
          "accessed": "2026-11-30",
          "status": "Consent-judgment record; later administrative approvals incomplete",
          "scope": "Related Digital / RD Michigan Property Owner I project",
          "summary": "The filed judgment and Exhibit B govern the modeled proposal. Specific judgment provisions take precedence over inconsistent township provisions; other applicable approvals are still required.",
          "model_use": "Keep proposed geometry distinct from installed buildings; check later revisions and the current zoning-map notation.",
          "locator": "Consent judgment section 18 and Exhibit B; prior full review",
          "evidence": "prior-review"
        },
        {
          "id": "consent-water",
          "category": "water",
          "title": "Water and sewer obligations in consent judgment",
          "authority": "Saline Township / Washtenaw County Circuit Court",
          "url": "https://salinetownship.org/wp-content/uploads/2026/09/SalineDataCenterConsentJudgmentFinalExecutionCopy492124804975v1.pdf",
          "document_date": "2025-10-15",
          "accessed": "2026-12-01",
          "status": "Documented conditions; implementation and water-system ownership need follow-up",
          "scope": "Water supply and onsite sewer for the proposed project",
          "summary": "The judgment includes neighboring-well restoration obligations and an onsite sewer system. It is not a metered water-use dataset or proof that all water permits and agreements are complete.",
          "model_use": "Acquire well permits, demand limits, ownership agreements, monitoring and wastewater approvals; do not equate closed-loop cooling with zero site water use.",
          "locator": "Water/sewer provisions, around p.15; indexed primary excerpt reviewed",
          "evidence": "primary-reviewed"
        },
        {
          "id": "mpsc-u21990",
          "category": "power",
          "title": "Conditional approval of DTE special contracts",
          "authority": "Michigan Public Service Commission",
          "url": "https://www.michigan.gov/mpsc/commission/events/2025/12/18/~/link.aspx?_id=5F5E5CA34D71466696AB507F9571E9FC&_z=z",
          "document_date": "2025-12-18",
          "accessed": "2026-12-01",
          "status": "Conditionally approved; appeal also recorded below",
          "scope": "DTE Electric and Green Chile Ventures LLC; 1,383 MW contracted load",
          "summary": "MPSC conditionally approved supply and storage arrangements with cost-recovery safeguards. The storage agreement is a utility resource obligation, not evidence of onsite battery equipment or present demand.",
          "model_use": "Represent contracted load and storage separately from installed capacity and actual power telemetry.",
          "locator": "Commission release, conditional approval and storage paragraphs",
          "evidence": "primary-reviewed"
        },
        {
          "id": "u21990-appeal",
          "category": "compliance",
          "title": "Attorney General appeal of contract approval",
          "authority": "Michigan Attorney General",
          "url": "https://www.michigan.gov/ag/news/press-releases/2026/04/17/ag-nessel-files-appeal-of-mpsc-approval-of-dtes-saline-data-center-contracts",
          "document_date": "2026-04-17",
          "accessed": "2026-12-01",
          "status": "Appeal filed; disposition not verified",
          "scope": "MPSC U-21990 contracts; separate from site construction approvals",
          "summary": "The Attorney General announced an appeal challenging the contract-approval procedure. Filing an appeal is not itself a reversal or finding that the site violates its permits.",
          "model_use": "Track appellate orders and any changed service conditions before updating power assumptions.",
          "locator": "Attorney General announcement",
          "evidence": "primary-reviewed"
        },
        {
          "id": "pti0000135",
          "category": "air",
          "title": "Generator permit PTI0000135 v1.0 identified by township",
          "authority": "Saline Township",
          "url": "https://salinetownship.org/wp-content/uploads/2026/09/01-28-2026_2-54-02_Saline-Township-Data-Center-FAQ-01.28.2026.pdf",
          "document_date": "2026-01-28",
          "accessed": "2026-12-01",
          "status": "Township reports issued EGLE permit; signed permit conditions not reviewed here",
          "scope": "14 emergency diesel generators and one diesel fire-water pump",
          "summary": "The township FAQ identifies the permit and equipment counts. It points to MiEnviro for the underlying application and conditions; permitted quantities are not evidence of installation.",
          "model_use": "Obtain the signed unit schedule, duty limits and revisions before treating all permitted units as operating.",
          "locator": "FAQ pp.8\u20139, Emissions",
          "evidence": "primary-reviewed"
        },
        {
          "id": "water-faq",
          "category": "water",
          "title": "Water demand estimate and conditional system ownership",
          "authority": "Saline Township",
          "url": "https://salinetownship.org/wp-content/uploads/2026/09/01-28-2026_2-54-02_Saline-Township-Data-Center-FAQ-01.28.2026.pdf",
          "document_date": "2026-01-28",
          "accessed": "2026-12-01",
          "status": "Developer estimate and conditional obligation; not consumption or ownership-transfer evidence",
          "scope": "Proposed site water system; construction wells have separate metering requirements",
          "summary": "The FAQ gives anticipated use of roughly 20,000 gallons/day, subject to further review. Township ownership is conditional; the developer would retain operating and maintenance costs.",
          "model_use": "Use as a dated demand assumption, not a meter observation or allocation limit. Retrieve actual ownership and service documents.",
          "locator": "FAQ pp.5\u20137 and p.10",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Parcel-level zoning map, rezoning history, final site-plan conditions and certificates of occupancy have not been fully reconciled to the modeled buildings.",
        "air": "Obtain the latest signed permits, amendments and equipment schedules; reconcile permitted, installed and running equipment separately.",
        "water": "Executed supply/withdrawal and sewer agreements, allocation limits, drought terms, stormwater coverage and metered consumption are not yet complete.",
        "power": "Executed service/interconnection agreements, load ramp, energization evidence and actual demand remain incomplete; announced MW is not measured consumption.",
        "compliance": "No complete inspection, enforcement, appeal and condition-closeout history has been assembled. This page makes no overall compliant/noncompliant determination."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "related-oracle-saline-mi",
        "retrieved": "2026-12-01",
        "crs": "EPSG:32617",
        "bounds_m": [
          260484.68074258353,
          4666273.606616534,
          263044.6807425835,
          4668833.606616534
        ],
        "bbox_wgs84": [
          -83.89809115160202,
          42.111996633008516,
          -83.86611443465078,
          42.135801568807075
        ],
        "size_px": 256,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_16TGM_20190801_1_L2A",
            "acquired": "2019-08-01T16:41:56.455000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_16TGM_20190801_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/GM/2019/8/S2B_16TGM_20190801_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/GM/2019/8/S2B_16TGM_20190801_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.002496,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/related-oracle-saline-mi/2019-08-01.jpg",
            "sha256": "5eb63163868d97ab0614cbeaebd0de8cf664ae53b1ae40b527c51fea5f87d4c4"
          },
          {
            "item_id": "S2B_17TKG_20220901_0_L2A",
            "acquired": "2022-09-01T16:31:53.786000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_17TKG_20220901_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/T/KG/2022/9/S2B_17TKG_20220901_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/T/KG/2022/9/S2B_17TKG_20220901_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.000861,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/related-oracle-saline-mi/2022-09-01.jpg",
            "sha256": "bff899d0d829230c5708e20db1c4fcdba5237807818e5d59e84fb7ea7f9eb863"
          },
          {
            "item_id": "S2A_16TGM_20240915_0_L2A",
            "acquired": "2024-09-15T16:31:51.914000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_16TGM_20240915_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/GM/2024/9/S2A_16TGM_20240915_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/GM/2024/9/S2A_16TGM_20240915_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.001949,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/related-oracle-saline-mi/2024-09-15.jpg",
            "sha256": "eaeb87e60f512270a0d3346ba953eaa875a97da306dd8094a2b220e84d60c37d"
          },
          {
            "item_id": "S2C_16TGM_20260528_0_L2A",
            "acquired": "2026-05-28T16:31:49.188000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_16TGM_20260528_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/GM/2026/5/S2C_16TGM_20260528_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/16/T/GM/2026/5/S2C_16TGM_20260528_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.013028,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/related-oracle-saline-mi/2026-05-28.jpg",
            "sha256": "9ffc09ede62e95b38833d7db0b32e54a0c4e40d92ce9acf44f0845befebe98a7"
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    },
    "martin-santa-clara-ca": {
      "schema_version": 1,
      "twin": "martin-santa-clara-ca",
      "reviewed": "2026-12-27",
      "coverage": "Partial public-record inventory for a frozen proposed design. Exemption/permit stages, installed condition and operation are distinct.",
      "records": [
        {
          "id": "cec-exemption",
          "category": "zoning",
          "title": "CEC order granting Small Power Plant Exemption",
          "authority": "California Energy Commission",
          "url": "https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=92668&tn=256855",
          "document_date": "2024-06-12",
          "accessed": "2026-12-25",
          "status": "Exemption granted; local permitting still separate",
          "scope": "651 Martin Avenue; APN 224-04-071; frozen 2024 proposed design",
          "summary": "Order certifies the FEIR and adopts its mitigation monitoring program. CEC exemption is not a current certificate of occupancy.",
          "model_use": "Context and proposed scope only; does not establish installed equipment, operation or compliance.",
          "locator": "Order conclusion, printed p.2",
          "evidence": "primary-reviewed"
        },
        {
          "id": "backup-design",
          "category": "air",
          "title": "Filed backup equipment and exhaust treatment",
          "authority": "California Energy Commission",
          "url": "https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=92396&tn=256587",
          "document_date": "2024-05-29",
          "accessed": "2026-12-25",
          "status": "Environmental review of proposed equipment; issued air permit not acquired",
          "scope": "651 Martin Avenue; APN 224-04-071; frozen 2024 proposed design",
          "summary": "Final EIR describes 44 diesel sets with exhaust-treatment equipment. This records a design, not installation or an air-district permit.",
          "model_use": "Context and proposed scope only; does not establish installed equipment, operation or compliance.",
          "locator": "\u00a73.3.2",
          "evidence": "primary-reviewed"
        },
        {
          "id": "water-design",
          "category": "water",
          "title": "Proposed recycled-water supply",
          "authority": "California Energy Commission",
          "url": "https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=92396&tn=256587",
          "document_date": "2024-05-29",
          "accessed": "2026-12-27",
          "status": "Proposed utility arrangement",
          "scope": "651 Martin Avenue; APN 224-04-071; frozen 2024 proposed design",
          "summary": "The EIR evaluates a recycled-water extension for adiabatic chiller cooling; executed service terms and metered use remain unknown.",
          "model_use": "Context and proposed scope only; does not establish installed equipment, operation or compliance.",
          "locator": "\u00a74.18, printed p.4.18-3 (PDF p.334); also printed p.3-7",
          "evidence": "primary-reviewed"
        },
        {
          "id": "power-design",
          "category": "power",
          "title": "Proposed Silicon Valley Power service",
          "authority": "California Energy Commission",
          "url": "https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=92396&tn=256587",
          "document_date": "2024-05-29",
          "accessed": "2026-12-25",
          "status": "Proposed electrical configuration",
          "scope": "651 Martin Avenue; APN 224-04-071; frozen 2024 proposed design",
          "summary": "Normal supply is SVP through two 100 MVA transformers in a 2-to-make-1 arrangement. The 121 MW summed standby generator nameplate includes redundancy and cannot be exported to the grid. Section 3.3.2 states up to 96 MW backup delivery; Appendix A uses 96.8 MW maximum facility load; section 3.3.10 uses 64 MW design IT load and 92.8/80.7 MW building-demand estimates. These boundaries need reconciliation before power modeling and are not measured demand or energy.",
          "model_use": "Context and proposed scope only; does not establish installed equipment, operation or compliance.",
          "locator": "\u00a7\u00a73.3.1, 3.3.2, 3.3.10; Appendix A pp.1\u20132",
          "evidence": "primary-reviewed"
        },
        {
          "id": "mitigation-program",
          "category": "compliance",
          "title": "Mitigation monitoring program adopted",
          "authority": "California Energy Commission",
          "url": "https://efiling.energy.ca.gov/GetDocument.aspx?DocumentContentId=92668&tn=256855",
          "document_date": "2024-06-12",
          "accessed": "2026-12-25",
          "status": "Conditions adopted; implementation/closeouts not verified",
          "scope": "651 Martin Avenue; APN 224-04-071; frozen 2024 proposed design",
          "summary": "The order adopts the FEIR mitigation program. No inspection or condition-closeout history was acquired; no overall compliance status is asserted.",
          "model_use": "Context and proposed scope only; does not establish installed equipment, operation or compliance.",
          "locator": "Conclusion and Order, printed p.2",
          "evidence": "primary-reviewed"
        }
      ],
      "gaps": {
        "zoning": "Obtain final city planning/building approvals, amendments, parcel mapping and occupancy/commissioning records; CEC exemption alone does not establish them.",
        "air": "Obtain Bay Area air-district issued permit and amendments with equipment IDs, emission limits and test records; proposed inventory is not an operating inventory.",
        "water": "Obtain executed potable/recycled-water and sewer terms, stormwater coverage and actual metering; design estimates are not consumption.",
        "power": "Obtain executed SVP service/interconnection and energization records and single-line. Reconcile 96/96.8 MW facility boundaries, 64 MW design IT and 92.8/80.7 MW building-demand estimates, transformer capacity and backup redundancy. Obtain synchronized facility/IT meters before energy or PUE validation.",
        "compliance": "Complete inspection, enforcement, appeal and mitigation-closeout history remains unavailable. No compliant/noncompliant determination is made."
      },
      "imagery": {
        "schema_version": 1,
        "twin": "martin-santa-clara-ca",
        "retrieved": "2026-12-25",
        "crs": "EPSG:32610",
        "bounds_m": [
          592289.9135906677,
          4135164.9809891083,
          594289.9135906677,
          4137164.9809891083
        ],
        "bbox_wgs84": [
          -121.95785633300495,
          37.3584115545686,
          -121.93502096670036,
          37.376637418750576
        ],
        "size_px": 200,
        "resolution_m": 10,
        "attribution": "Contains modified Copernicus Sentinel data; ESA / European Union, via Element 84 Earth Search.",
        "selection": "May\u2013September; rank by tile cloud cover, newest date, item ID; accept first crop with <=3% SCL cloud/shadow/snow/no-data. Same extent at every date. No inference of operation.",
        "frames": [
          {
            "item_id": "S2B_10SEG_20190912_1_L2A",
            "acquired": "2019-09-12T19:04:10.226000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_10SEG_20190912_1_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2019/9/S2B_10SEG_20190912_1_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2019/9/S2B_10SEG_20190912_1_L2A/SCL.tif",
            "tile_cloud_percent": 0.007153,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/martin-santa-clara-ca/2019-09-12.jpg",
            "sha256": "f9b0d9fa2641a52ffb26542b08eec614903bb529e34a7e6f04e6d791fa6f9d4f",
            "review_note": "Visually reviewed 2026-12-25: north-up parcel neighborhood, railway and airport runway context align with FEIR Figure 3-2; clear crop, common extent. Ten-metre resolution cannot resolve equipment or prove operation."
          },
          {
            "item_id": "S2B_10SEG_20220906_0_L2A",
            "acquired": "2022-09-06T19:04:11.383000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_10SEG_20220906_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2022/9/S2B_10SEG_20220906_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2022/9/S2B_10SEG_20220906_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.006762,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/martin-santa-clara-ca/2022-09-06.jpg",
            "sha256": "6cae908765cd5d5f0cb4195668aefa361f9f04d2c6c3e8515ebe01baf3da47b3",
            "review_note": "Visually reviewed 2026-12-25: north-up parcel neighborhood, railway and airport runway context align with FEIR Figure 3-2; clear crop, common extent. Ten-metre resolution cannot resolve equipment or prove operation."
          },
          {
            "item_id": "S2A_10SEG_20240930_0_L2A",
            "acquired": "2024-09-30T19:04:14.158000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_10SEG_20240930_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2024/9/S2A_10SEG_20240930_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2024/9/S2A_10SEG_20240930_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.014219,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/martin-santa-clara-ca/2024-09-30.jpg",
            "sha256": "11293e789cb48ae8cd9b29af81d8f235eacdd6029af85d3109ff898eac55bbbd",
            "review_note": "Visually reviewed 2026-12-25: north-up parcel neighborhood, railway and airport runway context align with FEIR Figure 3-2; clear crop, common extent. Ten-metre resolution cannot resolve equipment or prove operation."
          },
          {
            "item_id": "S2A_10SEG_20260912_0_L2A",
            "acquired": "2026-09-12T19:04:23.449000Z",
            "item_url": "https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_10SEG_20260912_0_L2A",
            "visual_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2026/9/S2A_10SEG_20260912_0_L2A/TCI.tif",
            "scl_url": "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/S/EG/2026/9/S2A_10SEG_20260912_0_L2A/SCL.tif",
            "tile_cloud_percent": 0.005494,
            "crop_obscured_percent": 0.0,
            "review": "context-reviewed",
            "image": "data/imagery/martin-santa-clara-ca/2026-09-12.jpg",
            "sha256": "e748abadf6512588da9ae4588e24aed7327680234a6418855695cb5f9134ff0f",
            "review_note": "Visually reviewed 2026-12-25: north-up parcel neighborhood, railway and airport runway context align with FEIR Figure 3-2; clear crop, common extent. Ten-metre resolution cannot resolve equipment or prove operation."
          }
        ],
        "gaps": [],
        "render_environment": {
          "python": "3.9.6",
          "rasterio": "1.4.3",
          "gdal": "3.9.3",
          "pillow": "11.3.0",
          "resampling": "bilinear RGB; nearest SCL",
          "jpeg_quality": 90,
          "jpeg_subsampling": 0
        }
      }
    }
  }
};
