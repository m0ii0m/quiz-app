<script setup>
import HeaderDisplay from '@/components/HeaderDisplay.vue';
import { onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ref, reactive } from 'vue';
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
  <div
    class="container d-flex flex-column align-items-center justify-content-start mt-5"
    style="max-width: 900px"
  >
    <h1 class="my-4 text-center w-100">Bienvenue Boss</h1>
    <router-link class="btn btn-primary mb-4" to="/admin/questions">
      Liste des questions
    </router-link>
  </div>
</template>
