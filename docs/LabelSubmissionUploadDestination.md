# LabelSubmissionUploadDestination
A destination to upload a CSV file of Fraud Labels to.

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**source_id** | **str** | The ID of this submission. | 
**source_type** | **str** | How the labels were submitted. Always `api_csv` for `POST /labels/upload`; the same file uploaded in the Dashboard is `dashboard_csv`. See `source_type` on `GET /label-submissions/{source_id}` for every value. | 
**upload_url** | **str** | The URL you will `PUT` your file to. | 
**upload_headers** | **Dict[str, List[str]]** | Object of headers you must include when making your `PUT` request.  Each key is a header name, and each value is the list of values to send for that header.  These include `If-None-Match: *`, which makes the upload write-once: each `upload_url` accepts exactly one file. A second `PUT` to the same URL is rejected with `412 Precondition Failed`, because the submission is already bound to the file it received. Upload a different file by requesting a new `upload_url`.  This matters for retries. If a `PUT` fails in a way that leaves you unsure whether it arrived — a dropped connection, a timeout — retrying it may come back `412`, which means the original `PUT` succeeded and the file is being processed. Treat that as success rather than as an upload failure. A `409` means a concurrent `PUT` to the same URL is in flight.  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

