# LabelSubmissionError
A stable error code and message describing why labels in a submission could not be applied.

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**code** | **str** | A stable, machine-readable code for the problem, such as `invalid_event_id` or `invalid_header`. The operation that returns the error lists the codes it can report. Branch on this rather than on `message`. | 
**message** | **str** | A human-readable explanation of the problem, for logs and display. Its wording can change, so don't parse it. | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

