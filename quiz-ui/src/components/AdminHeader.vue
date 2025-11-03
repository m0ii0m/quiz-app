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
  <nav class="navbar fixed-top admin-navbar">
    <div class="container-fluid">
      <span class="navbar-brand">Admin - Spooky Quiz</span>
      <div class="nav-buttons">
        <button @click="goToAdmin">Accueil Admin</button>
        <button @click="goToQuestions">Questions</button>
        <button @click="logout" class="logout-button">Se Déconnecter</button>
      </div>
    </div>
  </nav>
  <div style="height: 70px"></div>
</template>

<style scoped>
.admin-navbar {
  background-color: #333;
  border-bottom: 2px solid #9b59b6; /* Purple border for admin */
}

.navbar-brand {
  font-family: 'Creepster', cursive;
  font-size: 2em;
  color: #9b59b6; /* Purple brand color */
}

.nav-buttons button {
  background-color: transparent;
  color: #9b59b6;
  border: 1px solid #9b59b6;
  margin-left: 10px;
  font-family: 'Creepster', cursive;
}

.nav-buttons button:hover {
  background-color: #9b59b6;
  color: #fff;
}

.logout-button {
  color: #e74c3c;
  border-color: #e74c3c;
}

.logout-button:hover {
  background-color: #e74c3c;
  color: #fff;
}
</style>
