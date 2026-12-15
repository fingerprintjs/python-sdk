# LabelSubmissionBulkEvent
The labels to apply (or unset) for a single event.

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**event_id** | **str** | The event ID being labelled. Must be no more than 6 months old, and must appear only once in the submission. | 
**labels** | [**List[LabelSubmissionLabel]**](LabelSubmissionLabel.md) | The list of labels to submit. A label may appear only once per event. | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

