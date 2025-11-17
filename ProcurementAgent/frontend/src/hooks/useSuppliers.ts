import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../api/client";
import { Supplier } from "../types";

const SUPPLIERS_KEY = ["suppliers"];

export const useSuppliers = () => {
  return useQuery({
    queryKey: SUPPLIERS_KEY,
    queryFn: async () => {
      const response = await apiClient.get<Supplier[]>("/api/suppliers");
      return response.data;
    },
    staleTime: 60_000
  });
};

