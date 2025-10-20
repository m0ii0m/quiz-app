<script setup>
import HeaderDisplay from '@/components/HeaderDisplay.vue';
import quizApiService from '@/services/QuizApiService';
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import DebugService from '@/services/DebugService';

const router = useRouter();
const password = ref('');
const errorMsg = ref('');

function handleLogin() {
  const input = password.value.trim();
  const loginData = {
    password: input,
  };
  quizApiService.postLogin(loginData).then((response) => {
    if (response && response.status === 200) {
      const token = response.data.token;
      DebugService.log('Login successful, token:', token);
      localStorage.setItem('token', token);

      router.push('/admin');
    } else {
      const error = password.value.trim();
      errorMsg.value = 'Mot de passe incorrect. Veuillez réessayer.';
    }
  });
}
</script>

<template>
  <HeaderDisplay />
  <div class="container text-center" style="margin-top: 120px; max-width: 400px">
    <h2 class="mb-4">Connexion Admin Privilège</h2>

    <!-- Champ mot de passe -->
    <div class="mb-3">
      <input
        type="password"
        class="form-control"
        v-model="password"
        placeholder="Entrez le mot de passe (◣_◢)"
        @keyup.enter="handleLogin"
      />
      <div v-if="errorMsg" class="form-text text-danger mt-1">
        {{ errorMsg }}
      </div>
    </div>

    <button class="btn btn-primary w-100" @click="handleLogin">Se connecter</button>
  </div>
</template>

<style scoped>
/* Petite marge pour ne pas cacher le contenu sous le header */
body {
  padding-top: 70px;
}
</style>
