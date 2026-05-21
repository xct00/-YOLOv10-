<script setup lang="ts" name="LoginForm">
import type { FormInstance } from "element-plus";
import { ref, reactive, inject, useTemplateRef } from "vue";
import { useRouter, useRoute } from "vue-router";
import { ElMessage, ElNotification } from "element-plus";
import { User, Lock, CircleClose, UserFilled } from "@element-plus/icons-vue";
import { serviceConfig, HOME_URL } from "@/common/config";
import { getTimeState } from "@/common/utils";
import { useNamespace } from "@/composables";
import { useUserStore } from "@/pinia";

interface LoginForm {
  username: string;
  password: string;
}

const ns = useNamespace("login-form");

const route = useRoute();
const router = useRouter();
const userStore = useUserStore();
const switchLoginMode = inject("switchLoginMode") as (mode: string) => void;

const loginRules = {
  username: [{ required: true, message: "请输入账户名", trigger: "blur" }],
  password: [{ required: true, message: "请输入密码", trigger: "blur" }],
};

const loginFormRef = useTemplateRef<FormInstance>("loginFormRef");

const loading = ref(false);
const loginForm = reactive<LoginForm>({ username: "", password: "" });

const login = () => {
  loginFormRef.value?.validate(async valid => {
    if (!valid) return;
    loading.value = true;
    try {
      await userStore.login({ ...loginForm });

      let path = HOME_URL;
      const { query } = route;
      if (query.redirect) path = query.redirect as string;

      const otherQuery = getOtherQuery(query);
      if (Object.keys(otherQuery).length === 0) router.push(path);
      else router.push({ path, query: otherQuery });

      ElNotification.success({
        title: `欢迎登录 ${serviceConfig.layout.name}`,
        message: getTimeState(),
        duration: 3000,
      });
    } catch (e: any) {
      ElMessage.error(e?.message || "账户名或密码错误");
    } finally {
      loading.value = false;
    }
  });
};

const getOtherQuery = (query: any) => {
  return Object.keys(query).reduce((acc: any, cur) => {
    if (cur !== "redirect") acc[cur] = query[cur];
    return acc;
  }, {});
};

const resetForm = () => {
  loginFormRef.value?.resetFields();
};
</script>

<template>
  <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" size="large" :class="ns.b()">
    <el-form-item prop="username">
      <el-input
        v-model="loginForm.username"
        placeholder="请输入账户名"
        :prefix-icon="User"
        @keydown.enter="login"
      ></el-input>
    </el-form-item>

    <el-form-item prop="password">
      <el-input
        type="password"
        v-model="loginForm.password"
        placeholder="请输入密码"
        show-password
        autocomplete="new-password"
        :prefix-icon="Lock"
        @keydown.enter="login"
      ></el-input>
    </el-form-item>

    <el-form-item>
      <div :class="ns.e('btn')" class="flx-align-center-between">
        <el-button :icon="CircleClose" round @click="resetForm()" size="large">重置</el-button>
        <el-button :icon="UserFilled" round @click="login()" size="large" type="primary" :loading="loading">
          登录
        </el-button>
      </div>
    </el-form-item>

    <el-form-item>
      <div :class="ns.e('item')" class="flx-align-center-between">
        <el-button @click="switchLoginMode('register')" size="default">注册账号</el-button>
      </div>
    </el-form-item>
  </el-form>
</template>

<style lang="scss" scoped>
@use "./loginForm";
</style>
