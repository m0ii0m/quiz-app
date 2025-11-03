<script setup>
import { onMounted } from 'vue';
import { useRouter } from 'vue-router';
import AdminHeader from '@/components/AdminHeader.vue';

const router = useRouter();

onMounted(() => {
  const token = localStorage.getItem('token');
  if (!token) {
    alert("Vous devez vous connecter en tant qu'administrateur.");
    router.push('/admin/login');
  }
});
</script>

<template>
  <AdminHeader />
  <div class="admin-page-container">
    <h1>Bienvenue Boss</h1>
    <router-link class="questions-link" to="/admin/questions"> Liste des questions </router-link>
  </div>
</template>

<style scoped>
.admin-page-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding-top: 50px;
}

h1 {
  font-family: 'Creepster', cursive;
  color: #9b59b6;
  font-size: 4em;
  margin-bottom: 40px;
}

.questions-link {
  display: inline-block;
  padding: 15px 30px;
  font-family: 'Creepster', cursive;
  font-size: 1.8em;
  color: white;
  background-color: #8e44ad;
  text-decoration: none;
  border-radius: 5px;
  transition: background-color 0.3s;
}

.questions-link:hover {
  background-color: #9b59b6;
}
</style>
