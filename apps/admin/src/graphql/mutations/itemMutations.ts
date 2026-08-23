// export const UPDATE_ITEM_WITH_FIELDS = gql`
//   mutation UpdateItemWithFields($id: UUID!, $input: UpdateItemInput!) {
//     updateItemWithFields(id: $id, input: $input) {
//       id
//       name
//       displayName
//       description
//       path
//       sortOrder
//       template {
//         id
//         displayName
//       }
//       parent {
//         id
//         displayName
//       }
//       createdAt
//       updatedAt
//       fields {
//         id
//         templateField {
//           id
//           name
//           displayName
//           description
//           source
//           defaultValue
//           sortOrder
//           isShared
//           isUnversioned
//           isRequired
//           regex
//           minLength
//           maxLength
//           minValue
//           maxValue
//           fieldType {
//             id
//             name
//             displayName
//             description
//             storageType
//           }
//         }
//         value
//         updatedAt
//       }
//     }
//   }
// `;
