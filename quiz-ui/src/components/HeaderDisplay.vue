<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

function goToHomePage() {
  router.push('/');
}

function goToAdminPage() {
  router.push('/admin');
}

function goToAboutPage() {
  router.push('/about');
}
</script>

<template>
  <nav class="navbar navbar-light bg-light px-3 shadow-sm fixed-top">
    <div class="container-fluid d-flex justify-content-between align-items-center">
      <span class="navbar-brand mb-0 h1">Tom fait le travail</span>

      <div class="d-flex gap-2">
        <button class="btn btn-outline-primary" @click="goToHomePage">Accueil</button>
        <button class="btn btn-primary" @click="goToAdminPage">Admin</button>
        <button class="btn btn-secondary" @click="goToAboutPage">À propos de la vie</button>
      </div>
    </div>
  </nav>
</template>

<style scoped>
/* Pour éviter que le header cache le contenu */
body {
  padding-top: 70px;
}
</style>
