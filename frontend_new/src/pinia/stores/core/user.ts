import type { LoginParams } from "@/common/api/user";
import { ref } from "vue";
import { defineStore } from "pinia";
import { useRouteFn } from "@/composables";
import { resetRouter } from "@/router";
import { useLayoutStore } from "./layout";

export interface UserInfo {
  /** 用户 ID */
  userId?: string;
  /** 用户名 */
  username?: string;
  /** 用户性别 */
  sex?: string;
  /** 签名 */
  signature?: string;
  /** 用户邮箱 */
  email?: string;
  /** 用户联系方式 */
  phone?: string;
  /** 用户头像 */
  avatar?: string;
  /** 用户角色 */
  roles?: string[];
  /** 职位 */
  job?: string;
  /** 部门 */
  dept?: string;
  /** 注册时间 */
  registerTime?: string;
}

export const useUserStore = defineStore(
  "userStore",
  () => {
    const accessToken = ref("");
    const refreshToken = ref("");

    const userInfo = ref<UserInfo>({});
    const roles = ref<string[]>([]);
    const searchHistory = ref<RouterConfig[]>([]);

    // 锁屏状态
    const isLock = ref(false);
    // 锁屏密码
    const lockPassword = ref("");

    const login = async (loginParams: LoginParams) => {
      const formData = new FormData();
      formData.append("username", loginParams.username);
      formData.append("password", loginParams.password);

      const response = await fetch("/api/auth/login", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        let msg = "登录失败";
        try {
          const error = await response.json();
          msg = error.detail || msg;
        } catch {
          // ignore parse error
        }
        throw new Error(msg);
      }

      const data = await response.json();
      setToken(data.access_token, "");
      userInfo.value = {
        username: data.username,
        roles: ["user"],
      };
      return { accessToken: data.access_token, refreshToken: "" };
    };

    const getUserInfo = async () => {
      // 简化版：直接从 userInfo 返回，因为登录时已经保存了基本信息
      if (userInfo.value.username) {
        return userInfo.value;
      }
      // 如果没有用户信息，返回默认值
      const defaultInfo: UserInfo = {
        userId: "1",
        username: userInfo.value.username || "User",
        roles: ["user"],
      };
      setUserInfo(defaultInfo);
      return defaultInfo;
    };

    /**
     * 刷新 token（我们的后端暂不支持 refresh token，直接返回 false 触发重新登录）
     */
    const doRefreshToken = async () => {
      return false;
    };

    /**
     * 设置锁屏状态
     * @param status 锁屏状态
     */
    const setLockStatus = (status: boolean) => {
      isLock.value = status;
    };

    /**
     * 设置锁屏密码
     * @param password 锁屏密码
     */
    const setLockPassword = (password: string) => {
      lockPassword.value = password;
    };

    const logout = async () => {
      // 重置锁屏状态
      isLock.value = false;
      // 清空锁屏密码
      lockPassword.value = "";
      userInfo.value = {};
      clearPermission();

      const layoutStore = useLayoutStore();
      layoutStore.removeAllTabs();
      layoutStore.setKeepAliveName();
      resetRouter();
    };

    const clearPermission = () => {
      setToken("", "");
      setRoles([]);
    };

    const changeRoles = async (rolesParam: string[]) => {
      // 模拟新的 token
      const accessToken = rolesParam[0] + "-token";
      setToken(accessToken);
      setRoles(rolesParam); // 正常不是直接赋予角色，而是调用 this.getUserInfo(token)，根据 token 重新获取对应的角色
      // await this.getUserInfo(token);
      resetRouter();
      useRouteFn().initDynamicRoutes(rolesParam);
    };

    const setToken = (newAccessToken: string, newRefreshToken?: string) => {
      accessToken.value = newAccessToken;
      if (newRefreshToken) {
        refreshToken.value = newRefreshToken;
      }
    };

    const setUserInfo = (userInfoParam: UserInfo) => {
      userInfo.value = userInfoParam;
      roles.value = userInfoParam.roles || [];
    };

    const setRoles = (rolesParam: string[]) => (roles.value = rolesParam);

    const setSearchHistory = (searchHistoryParam: RouterConfig[]) => (searchHistory.value = searchHistoryParam);

    return {
      lockPassword,
      accessToken,
      refreshToken,
      userInfo,
      roles,
      searchHistory,
      isLock,

      login,
      logout,
      getUserInfo,
      doRefreshToken,
      clearPermission,
      changeRoles,
      setUserInfo,
      setToken,
      setRoles,
      setSearchHistory,
      setLockStatus,
      setLockPassword,
    };
  },
  {
    persist: {
      pick: ["accessToken", "refreshToken", "searchHistory", "isLock", "lockPassword"],
    },
  }
);
