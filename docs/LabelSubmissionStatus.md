# LabelSubmissionStatus
The status of the submission being processed:
* `queued` - Accepted, but not yet picked up for processing.
* `running` - Being parsed and recorded.
* `completed` - Finished processing. Individual events may still have been rejected or rows left unprocessable — see `total_rejected` and `total_unprocessable`.
* `failed` - Could not be processed at all (e.g. the upload wasn't a valid CSV).


## Enum

* `QUEUED` (value: `'queued'`)
* `RUNNING` (value: `'running'`)
* `COMPLETED` (value: `'completed'`)
* `FAILED` (value: `'failed'`)

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

