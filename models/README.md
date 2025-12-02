# Model Weights Directory

This directory should contain the trained ResNet-50 model weights.

## Expected File

**File:** `skin_resnet_multilabel.pth`

**Model Architecture:**

- Base: ResNet-50 (pretrained on ImageNet)
- Classification Head: Linear layer with 15 outputs (multi-label)
- Attributes: 15 cosmetic skin attributes

## Training the Model

The model should be trained separately (e.g., in Google Colab) using:

1. **Dataset**: Labeled skin images with cosmetic attributes
2. **Loss Function**: BCEWithLogitsLoss (multi-label)
3. **Optimizer**: Adam or SGD
4. **Training**: Fine-tune on your skin dataset

## Saving the Model

After training, save the model weights:

```python
# Save only the state dict (recommended)
torch.save(model.state_dict(), 'skin_resnet_multilabel.pth')
```

Then upload the `skin_resnet_multilabel.pth` file to this directory.

## Without Trained Weights

If the trained weights file is not present, the system will:

- Use ImageNet-pretrained ResNet-50 backbone
- Initialize the classification head randomly
- Still function but with lower accuracy
- Print a warning message

For production use, always train and provide the weights file.

## Attributes (15 classes)

The model predicts these cosmetic attributes:

1. dry_skin
2. oily_skin
3. combination_skin
4. uneven_tone
5. dullness
6. enlarged_pores
7. rough_texture
8. blackheads_whiteheads
9. mild_acne
10. dark_spots
11. redness
12. sunburn_tan
13. fine_lines
14. under_eye_circles
15. flakiness
