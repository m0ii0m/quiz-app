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
  <nav class="navbar fixed-top">
    <div class="container-fluid">
      <span class="navbar-brand">Spooky Quiz</span>
      <div class="nav-buttons">
        <button @click="goToHomePage">Accueil</button>
        <button @click="goToAdminPage">Admin</button>
        <button @click="goToAboutPage">À propos</button>
      </div>
    </div>
  </nav>
</template>

<style scoped>
.navbar {
  background-color: #1a1a1a;
  border-bottom: 2px solid #ff7f00;
  padding: 10px 20px;
  width: 100%;
  z-index: 1000;
}

.navbar-brand {
  font-family: 'Creepster', cursive;
  font-size: 2em;
  color: #ff7f00;
}

.nav-buttons button {
  background-color: transparent;
  color: #ff7f00;
  border: 1px solid #ff7f00;
  margin-left: 10px;
  font-family: 'Creepster', cursive;
}

.nav-buttons button:hover {
  background-color: #ff7f00;
  color: #1a1a1a;
}
</style>
