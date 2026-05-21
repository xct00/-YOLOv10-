<script setup lang="ts" name="Register">
import type { FormInstance } from "element-plus";
import { ref, reactive, inject, useTemplateRef } from "vue";
import { ElMessage } from "element-plus";
import { User, Lock, CircleClose, UserFilled, Avatar } from "@element-plus/icons-vue";
import { useNamespace } from "@/composables";

const ns = useNamespace("login-form");
const loading = ref(false);

const ruleForm = reactive({
  username: "",
  nickname: "",
  password: "",
  repeatPassword: "",
});

const ruleFormRef = useTemplateRef<FormInstance>("ruleFormRef");

const repeatPasswordRule = [
  {
    validator: (_: any, value: string, callback: (error?: string | Error | undefined) => void) => {
      if (value === "") {
        callback(new Error("请输入确认密码"));
      } else if (ruleForm.password !== value) {
        callback(new Error("两次密码不一致"));
      } else {
        callback();
      }
    },
    trigger: "blur",
  },
];

const rules = {
  username: [
    { required: true, message: "请输入账户名", trigger: "blur" },
    { min: 3, max: 20, message: "账户名长度为 3-20 个字符", trigger: "blur" },
    { pattern: /^[a-zA-Z0-9_]+$/, message: "只能包含字母、数字和下划线", trigger: "blur" },
  ],
  nickname: [
    { required: true, message: "请输入昵称", trigger: "blur" },
    { min: 2, max: 20, message: "昵称长度为 2-20 个字符", trigger: "blur" },
  ],
  password: [
    { required: true, message: "请输入密码", trigger: "blur" },
    { min: 6, message: "密码至少 6 位", trigger: "blur" },
  ],
};

const register = async () => {
  if (!ruleFormRef.value) return;
  const valid = await ruleFormRef.value.validate().catch(() => false);
  if (!valid) return;

  loading.value = true;
  try {
    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        username: ruleForm.username,
        nickname: ruleForm.nickname,
        password: ruleForm.password,
      }),
    });

    if (!res.ok) {
      let msg = "注册失败";
      try {
        const err = await res.json();
        msg = err.detail || msg;
      } catch {
        // ignore parse error
      }
      throw new Error(msg);
    }

    ElMessage.success("注册成功，请登录");
    switchLoginMode("login");
  } catch (e: any) {
    ElMessage.error(e?.message || "注册失败");
  } finally {
    loading.value = false;
  }
};

const switchLoginMode = inject("switchLoginMode") as (mode: string) => void;

const onBack = () => {
  switchLoginMode("login");
};
</script>

<template>
  <el-form ref="ruleFormRef" :model="ruleForm" :rules="rules" size="large" :class="ns.b()">
    <el-form-item prop="username">
      <el-input clearable v-model="ruleForm.username" placeholder="账户名（用于登录）" :prefix-icon="User" />
    </el-form-item>

    <el-form-item prop="nickname">
      <el-input clearable v-model="ruleForm.nickname" placeholder="昵称（显示名称）" :prefix-icon="Avatar" />
    </el-form-item>

    <el-form-item prop="password">
      <el-input
        clearable
        show-password
        v-model="ruleForm.password"
        placeholder="密码（至少 6 位）"
        :prefix-icon="Lock"
      />
    </el-form-item>

    <el-form-item :rules="repeatPasswordRule" prop="repeatPassword">
      <el-input
        clearable
        show-password
        v-model="ruleForm.repeatPassword"
        placeholder="确认密码"
        :prefix-icon="Lock"
        @keydown.enter="register"
      />
    </el-form-item>

    <el-form-item>
      <div :class="ns.e('btn')" class="flx-align-center-between">
        <el-button :icon="UserFilled" round @click="register" size="large" type="primary" :loading="loading">
          注册
        </el-button>
        <el-button :icon="CircleClose" round size="large" @click="onBack">返回登录</el-button>
      </div>
    </el-form-item>
  </el-form>
</template>

<style lang="scss" scoped>
@use "../loginForm";
</style>
