<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

function goToQuestions() {
  router.push('/admin/questions');
}

function logout() {
  if (confirm('Êtes-vous sûr de vouloir vous déconnecter ?')) {
    localStorage.removeItem('token');
    router.push('/admin/login');
  }
}

function goToAdmin() {
  router.push('/admin');
}
</script>

<template>
  <nav class="navbar navbar-light bg-light px-3 shadow-sm fixed-top">
    <div class="container-fluid d-flex justify-content-between align-items-center">
      <span class="navbar-brand mb-0 h1">Administration</span>

      <div class="d-flex gap-2">
        <button class="btn btn-outline-primary" @click="goToAdmin">Accueil Admin</button>
        <button class="btn btn-outline-primary" @click="goToQuestions">Questions</button>

        <button class="btn btn-outline-danger" @click="logout">Se Déconnecter</button>
      </div>
    </div>
  </nav>
  <div style="height: 70px"></div>
</template>
