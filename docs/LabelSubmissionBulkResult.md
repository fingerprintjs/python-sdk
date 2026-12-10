# LabelSubmissionBulkResult
The result of a bulk label submission.

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**source_id** | **str** | The ID of this submission. | 
**source_type** | **str** | How the labels were submitted. Always `server_api` for `POST /labels/bulk`. See `source_type` on `GET /label-submissions/{source_id}` for every value. | 
**status** | [**LabelSubmissionBulkOutcome**](LabelSubmissionBulkOutcome.md) |  | 
**errors** | **Dict[str, List[LabelSubmissionError]]** | Map of Event IDs to the reasons they were rejected. Omitted when `status` is `queued`. | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

