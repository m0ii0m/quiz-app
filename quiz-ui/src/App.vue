<script setup>
import { RouterView, useRoute } from 'vue-router';
import { computed } from 'vue';
import HeaderDisplay from './components/HeaderDisplay.vue';

const route = useRoute();
const isAdminPage = computed(() => route.path.startsWith('/admin'));
</script>

<template>
  <div class="app-container">
    <HeaderDisplay v-if="!isAdminPage" />
    <main class="content" :class="{ 'no-padding-top': isAdminPage }">
      <RouterView />
    </main>
  </div>
</template>

<style scoped>
.app-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.content {
  flex: 1;
  padding-top: 80px; /* Adjust this value based on the actual height of your header */
  width: 100%;
}

.content.no-padding-top {
  padding-top: 0;
}
</style>
