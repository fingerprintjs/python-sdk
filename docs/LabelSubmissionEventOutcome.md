# LabelSubmissionEventOutcome
The result of labelling the event:
* `applied` - The labels were stored, changing the event's labelled state.
* `unchanged` - The event's labelled state already matched every submitted label, nothing was changed.
* `rejected` - The labels could not be stored, and the event's labelled state is unchanged. See `errors`.


## Enum

* `APPLIED` (value: `'applied'`)
* `UNCHANGED` (value: `'unchanged'`)
* `REJECTED` (value: `'rejected'`)

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

