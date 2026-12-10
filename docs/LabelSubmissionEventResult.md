# LabelSubmissionEventResult
The result of a synchronous label submission.

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**source_id** | **str** | The ID of this submission. | 
**source_type** | **str** | How the labels were submitted. Always `server_api` for `POST /labels`. See `source_type` on `GET /label-submissions/{source_id}` for every value. | 
**event_id** | **str** | The event ID that was labelled. | 
**status** | [**LabelSubmissionEventOutcome**](LabelSubmissionEventOutcome.md) |  | 
**errors** | [**List[LabelSubmissionError]**](LabelSubmissionError.md) | The reasons the labels were rejected. Omitted unless `status` is `rejected`. | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

