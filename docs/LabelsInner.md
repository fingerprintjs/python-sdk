# LabelsInner
## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**label** | **str** | Customer-facing label name defined by the customer. | 
**category** | **str** | The fraud category of the label, chosen when the label was created, for example `payment_fraud` or `account_takeover`. | [optional] 
**prediction** | **bool** |  | [optional] 
**ml_score** | **float** | Raw model score between 0 and 1. | [optional] 
**version** | **str** | The version of the model that produced this prediction. Each label has a separate model for each platform (web, iOS and Android) with its own version, so compare versions only for the same label and platform. | [optional] 
**threshold** | **float** | The threshold this prediction used. `prediction` is `true` when `ml_score` is greater than or equal to `threshold`. You can change the threshold for each label in the Dashboard. | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)

