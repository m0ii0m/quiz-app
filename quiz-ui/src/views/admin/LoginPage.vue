<script setup>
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
      errorMsg.value = 'Mot de passe incorrect. Veuillez réessayer.';
    }
  });
}
</script>

<template>
  <div class="login-container">
    <h2>Connexion Admin Privilège</h2>

    <div class="login-form">
      <input
        type="password"
        v-model="password"
        placeholder="Entrez le mot de passe (◣_◢)"
        @keyup.enter="handleLogin"
      />
      <div v-if="errorMsg" class="error-msg">
        {{ errorMsg }}
      </div>
      <button @click="handleLogin">Se connecter</button>
      <router-link to="/" class="home-link">Retour à l'accueil du quiz</router-link>
    </div>
  </div>
</template>

<style scoped>
.login-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background-color: var(--color-background);
}

h2 {
  font-family: 'Creepster', cursive;
  color: #9b59b6;
  font-size: 2.5em;
  margin-bottom: 30px;
}

.login-form {
  width: 100%;
  max-width: 400px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

input[type='password'] {
  padding: 15px;
  font-size: 1.1em;
  background-color: #333;
  border: 1px solid #9b59b6;
  color: #ecf0f1;
  border-radius: 5px;
  text-align: center;
}

button {
  font-family: 'Creepster', cursive;
  border: none;
  padding: 15px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 1.5em;
  background-color: #8e44ad;
  color: white;
  border-radius: 5px;
}

button:hover {
  background-color: #9b59b6;
}

.error-msg {
  color: #e74c3c;
  text-align: center;
}

.home-link {
  color: #bdc3c7;
  text-align: center;
  text-decoration: none;
  margin-top: 10px;
  transition: color 0.3s;
}

.home-link:hover {
  color: #ecf0f1;
}
</style>
