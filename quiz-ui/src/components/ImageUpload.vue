<script setup>
import { ref, onMounted, watch } from 'vue';
const emit = defineEmits(['file-change']);
const props = defineProps(['fileDataUrl']);
const isSaving = ref(false);
const fileReader = new FileReader();
const fileInput = ref(null);
const file = ref(null);
const imageDataUrl = ref('');

watch(
  () => props.fileDataUrl,
  (newValue, oldValue) => {
    if (newValue !== oldValue) {
      imageDataUrl.value = newValue;
    }
  }
);

onMounted(() => {
  fileReader.addEventListener(
    'load',
    () => {
      // fileReader holds a b64 string of the image
      imageDataUrl.value = fileReader.result;
      isSaving.value = false;
      emit('file-change', imageDataUrl.value);
    },
    false
  );
});
function fileChange(event) {
  isSaving.value = true;
  const input = event.target;
  file.value = input.files[0];
  fileReader.readAsDataURL(file.value);
}
function clickRemoveImageHandler(event) {
  event.preventDefault();
  file.value = null;
  emit('file-change', '');
  if (fileInput.value) {
    fileInput.value.value = '';
  }
}
</script>

<template>
  <input
    tabindex="-1"
    type="file"
    name="uploadInput"
    :disabled="isSaving"
    @change="fileChange"
    accept="image/jpeg, image/png, image/gif"
    class="input-file"
    ref="fileInput"
  />
  <a class="remove-link" href="#" v-if="imageDataUrl" @click="clickRemoveImageHandler"
    >Supprimer l'image</a
  >
</template>

<style scoped>
.remove-link {
  display: block;
}
</style>
